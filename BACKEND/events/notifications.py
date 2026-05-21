from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification


def creer_notification(destinataire, evenement, message):
    """Cree une notification interne visible dans la barre de navigation."""
    Notification.objects.create(
        destinataire=destinataire,
        evenement=evenement,
        message=message,
    )


def notifier_participants_evenement(evenement, message):
    """Notifie tous les participants encore concernes par un evenement."""
    inscriptions = evenement.inscription_set.exclude(statut="annulee").select_related("participant")
    for inscription in inscriptions:
        creer_notification(inscription.participant, evenement, message)


def notifier_demande_inscription(inscription):
    creer_notification(
        inscription.participant,
        inscription.evenement,
        f"Votre demande d'inscription a {inscription.evenement.titre} est en attente de confirmation.",
    )


def notifier_inscription_confirmee(inscription):
    creer_notification(
        inscription.participant,
        inscription.evenement,
        f"Votre inscription a {inscription.evenement.titre} est confirmee.",
    )


def notifier_inscription_annulee(inscription, destinataire=None):
    creer_notification(
        destinataire or inscription.participant,
        inscription.evenement,
        f"Votre inscription a {inscription.evenement.titre} a ete annulee.",
    )


def envoyer_email_confirmation(inscription):
    participant = inscription.participant
    send_mail(
        "Inscription confirmee",
        f"Bonjour {participant.get_full_name() or participant.username}, votre inscription a {inscription.evenement.titre} est confirmee.",
        None,
        [participant.email] if participant.email else [],
        fail_silently=True,
    )


def envoyer_rappel_participant(inscription):
    evenement = inscription.evenement
    participant = inscription.participant
    send_mail(
        f"Rappel : {evenement.titre} commence bientot",
        f"Bonjour {participant.get_full_name() or participant.username}, "
        f"l'evenement {evenement.titre} commence le "
        f"{timezone.localtime(evenement.date_debut):%d/%m/%Y a %H:%M}.",
        None,
        [participant.email] if participant.email else [],
        fail_silently=True,
    )
    creer_notification(
        participant,
        evenement,
        f"Rappel : {evenement.titre} commence dans environ 24h.",
    )
