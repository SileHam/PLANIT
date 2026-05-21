from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .decorators import role_required
from .forms import (
    InscriptionUtilisateurForm,
    ProfilForm,
    UtilisateurCreationForm,
    UtilisateurModificationForm,
)
from .models import CustomUser


def redirection_apres_login(user):
    if user.est_participant():
        return "events:mes_inscriptions"
    if user.est_organisateur():
        return "events:dashboard_organisateur"
    if user.est_admin_role():
        return "events:admin_dashboard"
    return "events:index"


def inscription(request):
    if request.method == "POST":
        form = InscriptionUtilisateurForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Compte cree avec succes.")
            return redirect(redirection_apres_login(user))
    else:
        form = InscriptionUtilisateurForm()
    return render(request, "accounts/inscription.html", {"form": form})


class ConnexionView(LoginView):
    template_name = "accounts/connexion.html"

    def get_success_url(self):
        return reverse(redirection_apres_login(self.request.user))


class DeconnexionView(LogoutView):
    pass


@login_required
def profil(request):
    if request.method == "POST":
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis a jour.")
            return redirect("accounts:profil")
    else:
        form = ProfilForm(instance=request.user)
    return render(request, "accounts/profil.html", {"form": form})


@login_required
@role_required("admin")
def utilisateurs(request):
    utilisateurs = CustomUser.objects.order_by("username")
    return render(request, "accounts/utilisateurs.html", {"utilisateurs": utilisateurs})


@login_required
@role_required("admin")
def creer_utilisateur(request):
    if request.method == "POST":
        form = UtilisateurCreationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur créé avec succès.")
            return redirect("accounts:utilisateurs")
    else:
        form = UtilisateurCreationForm()
    return render(
        request,
        "accounts/utilisateur_form.html",
        {"form": form, "titre": "Créer un utilisateur"},
    )


@login_required
@role_required("admin")
def modifier_utilisateur(request, pk):
    utilisateur = get_object_or_404(CustomUser, pk=pk)
    if request.method == "POST":
        form = UtilisateurModificationForm(request.POST, request.FILES, instance=utilisateur)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur modifié.")
            return redirect("accounts:utilisateurs")
    else:
        form = UtilisateurModificationForm(instance=utilisateur)
    return render(
        request,
        "accounts/utilisateur_form.html",
        {"form": form, "titre": "Modifier un utilisateur"},
    )


@login_required
@role_required("admin")
def supprimer_utilisateur(request, pk):
    utilisateur = get_object_or_404(CustomUser, pk=pk)
    if utilisateur == request.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
        return redirect("accounts:utilisateurs")
    if request.method == "POST":
        utilisateur.delete()
        messages.success(request, "Utilisateur supprimé.")
        return redirect("accounts:utilisateurs")
    return render(
        request,
        "accounts/confirmer_suppression_utilisateur.html",
        {"utilisateur": utilisateur},
    )
