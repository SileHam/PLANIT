from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Evenement
from events.notifications import envoyer_rappel_participant


class Command(BaseCommand):
    help = "Envoie les emails de rappel 24h avant les evenements."

    def handle(self, *args, **options):
        maintenant = timezone.now()
        debut_fenetre = maintenant + timezone.timedelta(hours=23, minutes=30)
        fin_fenetre = maintenant + timezone.timedelta(hours=24, minutes=30)
        evenements = Evenement.objects.filter(
            statut="actif",
            date_debut__gte=debut_fenetre,
            date_debut__lte=fin_fenetre,
        )

        total = 0
        for evenement in evenements:
            inscriptions = evenement.inscription_set.filter(
                statut="confirmee"
            ).select_related("participant")
            for inscription in inscriptions:
                envoyer_rappel_participant(inscription)
                total += 1

        self.stdout.write(self.style.SUCCESS(f"{total} rappel(s) envoye(s)."))
