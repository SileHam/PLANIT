from django.db.models import Count, Q, Sum
from django.utils.dateparse import parse_date

from .models import Inscription
from .notifications import (
    envoyer_email_confirmation,
    notifier_inscription_annulee,
    notifier_inscription_confirmee,
)


def utilisateur_peut_gerer_evenement(user, evenement):
    """Un evenement est gerable par son organisateur ou par un admin."""
    return user.is_authenticated and (user.est_admin_role() or evenement.organisateur == user)


def evenements_avec_compteurs(queryset):
    """Ajoute les compteurs utilises dans les dashboards."""
    return queryset.select_related("organisateur").annotate(
        total_inscriptions=Count("inscription"),
        inscriptions_confirmees_count=Count(
            "inscription",
            filter=Q(inscription__statut="confirmee"),
        ),
    ).order_by("date_debut")


def filtrer_evenements(evenements, recherche="", lieu="", date="", categorie="", disponibles=None):
    """Applique les filtres de la page d'accueil."""
    if recherche:
        evenements = evenements.filter(
            Q(titre__icontains=recherche)
            | Q(description__icontains=recherche)
            | Q(categorie__icontains=recherche)
        )
    if categorie:
        evenements = evenements.filter(categorie__iexact=categorie)
    if lieu:
        evenements = evenements.filter(lieu__icontains=lieu)
    if date:
        parsed_date = parse_date(date)
        if parsed_date:
            evenements = evenements.filter(date_debut__date=parsed_date)
    if disponibles:
        evenements = evenements.filter(places_restantes__gt=0)
    return evenements


def statistiques_accueil(evenements_publics):
    """Calcule les chiffres affiches sur l'accueil."""
    return {
        "total_evenements": evenements_publics.count(),
        "total_inscriptions": Inscription.objects.count(),
        "places_disponibles": evenements_publics.aggregate(total=Sum("places_restantes"))["total"] or 0,
    }


def statistiques_evenements(evenements):
    """Calcule les chiffres communs aux dashboards."""
    return {
        "total_evenements": evenements.count(),
        "total_inscriptions": evenements.aggregate(total=Sum("total_inscriptions"))["total"] or 0,
        "evenements_actifs": evenements.filter(statut="actif").count(),
        "capacite_totale": evenements.aggregate(total=Sum("capacite_max"))["total"] or 0,
    }


def creer_inscription_depuis_formulaire(form, participant, evenement):
    """Construit une inscription en attente a partir du formulaire."""
    inscription = form.save(commit=False)
    inscription.participant = participant
    inscription.evenement = evenement
    inscription.statut = "en_attente"
    inscription.save()
    return inscription


def confirmer_inscription_service(inscription):
    """Confirme une inscription et declenche les effets associes."""
    inscription.statut = "confirmee"
    inscription.save(update_fields=["statut"])
    inscription.evenement.synchroniser_places()
    notifier_inscription_confirmee(inscription)
    envoyer_email_confirmation(inscription)


def annuler_inscription_service(inscription, destinataire=None):
    """Annule une inscription et synchronise les places."""
    inscription.statut = "annulee"
    inscription.save(update_fields=["statut"])
    inscription.evenement.synchroniser_places()
    notifier_inscription_annulee(inscription, destinataire=destinataire)


def message_changement_evenement(evenement, ancien_statut):
    """Retourne le message adapte apres modification ou annulation."""
    if ancien_statut != "annule" and evenement.statut == "annule":
        return f"L'evenement {evenement.titre} a ete annule."
    return f"L'evenement {evenement.titre} a ete modifie."
