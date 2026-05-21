from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from .exports import export_participants_excel, export_participants_pdf
from .forms import EvenementForm, InscriptionForm
from .models import Evenement, Inscription
from .notifications import notifier_demande_inscription, notifier_participants_evenement
from .services import (
    annuler_inscription_service,
    confirmer_inscription_service,
    creer_inscription_depuis_formulaire,
    evenements_avec_compteurs,
    filtrer_evenements,
    message_changement_evenement,
    statistiques_accueil,
    statistiques_evenements,
    utilisateur_peut_gerer_evenement,
)


def index(request):
    """Page d'accueil : catalogue public avec recherche, filtres et pagination."""
    evenements_publics = Evenement.objects.filter(est_public=True, statut="actif")
    recherche = request.GET.get("q", "").strip()
    lieu = request.GET.get("lieu", "").strip()
    date = request.GET.get("date", "").strip()
    categorie = request.GET.get("categorie", "").strip()
    disponibles = request.GET.get("disponibles")
    categories = (
        evenements_publics
        .exclude(categorie="")
        .order_by("categorie")
        .values_list("categorie", flat=True)
        .distinct()
    )

    evenements = evenements_avec_compteurs(evenements_publics)
    evenements = filtrer_evenements(evenements, recherche, lieu, date, categorie, disponibles)

    query_params = request.GET.copy()
    query_params.pop("page", None)
    querystring = query_params.urlencode()

    paginator = Paginator(evenements, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "events/index.html",
        {
            "evenements": page_obj,
            "page_obj": page_obj,
            "recherche": recherche,
            "lieu": lieu,
            "date": date,
            "categorie": categorie,
            "categories": categories,
            "disponibles": disponibles,
            "stats_accueil": statistiques_accueil(evenements_publics),
            "pagination_query": f"{querystring}&" if querystring else "",
        },
    )


def detail_evenement(request, pk):
    """Affiche le detail d'un evenement public actif."""
    evenement = get_object_or_404(
        Evenement.objects.select_related("organisateur"),
        pk=pk,
        est_public=True,
        statut="actif",
    )
    inscription_existante = None
    if request.user.is_authenticated:
        inscription_existante = Inscription.objects.filter(
            evenement=evenement, participant=request.user
        ).first()
    return render(
        request,
        "events/detail.html",
        {
            "evenement": evenement,
            "form": InscriptionForm(),
            "inscription_existante": inscription_existante,
            "nb_inscrits": evenement.inscriptions_confirmees,
        },
    )


@login_required
@role_required("organisateur", "admin")
def creer_evenement(request):
    """Cree un evenement et associe l'utilisateur connecte comme organisateur."""
    if request.method == "POST":
        form = EvenementForm(request.POST, request.FILES)
        if form.is_valid():
            evenement = form.save(commit=False)
            evenement.organisateur = request.user
            evenement.places_restantes = evenement.capacite_max
            evenement.save()
            messages.success(request, "Evenement cree avec succes.")
            return redirect("events:dashboard_organisateur")
    else:
        form = EvenementForm()
    return render(request, "events/evenement_form.html", {"form": form, "titre": "Creer un evenement"})


@login_required
@role_required("organisateur", "admin")
def modifier_evenement(request, pk):
    """Modifie un evenement et notifie les participants si necessaire."""
    evenement = get_object_or_404(Evenement, pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, evenement):
        messages.error(request, "Vous ne pouvez modifier que vos evenements.")
        return redirect("events:dashboard_organisateur")
    if request.method == "POST":
        ancien_statut = evenement.statut
        form = EvenementForm(request.POST, request.FILES, instance=evenement)
        if form.is_valid():
            form.save()
            evenement.synchroniser_places()
            if form.changed_data:
                notifier_participants_evenement(
                    evenement,
                    message_changement_evenement(evenement, ancien_statut),
                )
            messages.success(request, "Evenement modifie.")
            return redirect("events:dashboard_organisateur")
    else:
        form = EvenementForm(instance=evenement)
    return render(request, "events/evenement_form.html", {"form": form, "titre": "Modifier l'evenement"})


@login_required
@role_required("organisateur", "admin")
def supprimer_evenement(request, pk):
    """Supprime un evenement apres confirmation."""
    evenement = get_object_or_404(Evenement, pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, evenement):
        messages.error(request, "Vous ne pouvez supprimer que vos evenements.")
        return redirect("events:dashboard_organisateur")
    if request.method == "POST":
        evenement.delete()
        messages.success(request, "Evenement supprime.")
        return redirect("events:dashboard_organisateur")
    return render(request, "events/confirmer_suppression.html", {"evenement": evenement})


@login_required
@role_required("participant")
def inscrire_evenement(request, pk):
    """Cree une demande d'inscription en attente pour un participant."""
    evenement = get_object_or_404(Evenement, pk=pk, statut="actif", est_public=True)
    if request.method != "POST":
        return redirect("events:detail", pk=pk)

    form = InscriptionForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Le formulaire d'inscription est invalide.")
        return redirect("events:detail", pk=pk)

    with transaction.atomic():
        evenement = Evenement.objects.select_for_update().get(pk=pk)
        if Inscription.objects.filter(participant=request.user, evenement=evenement).exists():
            messages.warning(request, "Vous etes deja inscrit a cet evenement.")
            return redirect("events:detail", pk=pk)
        if not evenement.est_inscription_ouverte():
            messages.error(request, "Inscription impossible : evenement complet ou ferme.")
            return redirect("events:detail", pk=pk)

        inscription = creer_inscription_depuis_formulaire(form, request.user, evenement)

    notifier_demande_inscription(inscription)
    messages.success(request, "Demande d'inscription envoyee. Elle attend la confirmation de l'organisateur.")
    return redirect("events:mes_inscriptions")


@login_required
@role_required("participant")
def annuler_inscription(request, pk):
    """Permet au participant d'annuler sa propre inscription."""
    inscription = get_object_or_404(Inscription, pk=pk, participant=request.user)
    if request.method == "POST":
        if not inscription.peut_annuler():
            messages.error(request, "Annulation impossible moins de 24h avant l'evenement.")
            return redirect("events:mes_inscriptions")
        annuler_inscription_service(inscription, destinataire=request.user)
        messages.success(request, "Inscription annulee.")
    return redirect("events:mes_inscriptions")


@login_required
@role_required("participant")
def mes_inscriptions(request):
    inscriptions = Inscription.objects.filter(participant=request.user).select_related("evenement")
    return render(request, "events/mes_inscriptions.html", {"inscriptions": inscriptions})


@login_required
@role_required("organisateur", "admin")
def dashboard_organisateur(request):
    if request.user.est_admin_role():
        evenements = Evenement.objects.all()
    else:
        evenements = Evenement.objects.filter(organisateur=request.user)
    evenements = evenements_avec_compteurs(evenements)
    stats = statistiques_evenements(evenements)
    return render(request, "events/dashboard.html", {"evenements": evenements, "stats": stats})


@login_required
@role_required("organisateur", "admin")
def liste_inscrits(request, pk):
    evenement = get_object_or_404(Evenement, pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, evenement):
        messages.error(request, "Acces refuse.")
        return redirect("events:dashboard_organisateur")
    inscriptions = evenement.inscription_set.select_related("participant")
    return render(request, "events/liste_inscrits.html", {"evenement": evenement, "inscriptions": inscriptions})


@login_required
@role_required("organisateur", "admin")
def confirmer_inscription(request, pk):
    """Confirme une inscription depuis la liste des participants."""
    inscription = get_object_or_404(Inscription.objects.select_related("evenement", "participant"), pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, inscription.evenement):
        messages.error(request, "Acces refuse.")
        return redirect("events:dashboard_organisateur")
    if request.method == "POST":
        if inscription.evenement.places_restantes <= 0 and not inscription.est_confirmee:
            messages.error(request, "Impossible de confirmer : evenement complet.")
        else:
            confirmer_inscription_service(inscription)
            messages.success(request, "Inscription confirmee.")
    return redirect("events:liste_inscrits", pk=inscription.evenement.pk)


@login_required
@role_required("organisateur", "admin")
def annuler_inscription_staff(request, pk):
    inscription = get_object_or_404(Inscription.objects.select_related("evenement", "participant"), pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, inscription.evenement):
        messages.error(request, "Acces refuse.")
        return redirect("events:dashboard_organisateur")
    if request.method == "POST":
        annuler_inscription_service(inscription)
        messages.success(request, "Inscription annulee.")
    return redirect("events:liste_inscrits", pk=inscription.evenement.pk)


@login_required
@role_required("admin")
def admin_dashboard(request):
    evenements = evenements_avec_compteurs(Evenement.objects.all())
    stats = statistiques_evenements(evenements)
    return render(request, "events/admin_dashboard.html", {"evenements": evenements, "stats": stats})


@login_required
@role_required("organisateur", "admin")
def export_excel(request, pk):
    evenement = get_object_or_404(Evenement, pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, evenement):
        messages.error(request, "Acces refuse.")
        return redirect("events:dashboard_organisateur")
    return export_participants_excel(evenement)


@login_required
@role_required("organisateur", "admin")
def export_pdf(request, pk):
    evenement = get_object_or_404(Evenement, pk=pk)
    if not utilisateur_peut_gerer_evenement(request.user, evenement):
        messages.error(request, "Acces refuse.")
        return redirect("events:dashboard_organisateur")
    return export_participants_pdf(evenement)


@login_required
def marquer_notifications_lues(request):
    request.user.notification_set.filter(est_lue=False).update(est_lue=True)
    messages.success(request, "Notifications marquees comme lues.")
    return redirect(request.META.get("HTTP_REFERER", "events:index"))
