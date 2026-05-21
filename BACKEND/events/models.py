from django.conf import settings
from django.db import models
from django.utils import timezone


class Evenement(models.Model):
    STATUTS = [
        ("actif", "Actif"),
        ("annule", "Annule"),
        ("termine", "Termine"),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField()
    categorie = models.CharField(max_length=120, blank=True, default="General")
    date_debut = models.DateTimeField()
    date_fin = models.DateTimeField()
    lieu = models.CharField(max_length=300)
    capacite_max = models.PositiveIntegerField()
    places_restantes = models.PositiveIntegerField()
    est_public = models.BooleanField(default=True)
    banniere = models.ImageField(upload_to="events/", blank=True)
    organisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    statut = models.CharField(choices=STATUTS, default="actif", max_length=20)

    class Meta:
        ordering = ["date_debut"]

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.pk and not self.places_restantes:
            self.places_restantes = self.capacite_max
        super().save(*args, **kwargs)

    @property
    def inscriptions_confirmees(self):
        if hasattr(self, "inscriptions_confirmees_count"):
            return self.inscriptions_confirmees_count
        return self.inscription_set.filter(statut="confirmee").count()

    @property
    def pourcentage_remplissage(self):
        if self.capacite_max == 0:
            return 0
        return int((self.inscriptions_confirmees / self.capacite_max) * 100)

    def synchroniser_places(self):
        """Recalcule les places restantes à partir des inscriptions confirmées."""
        self.places_restantes = max(self.capacite_max - self.inscriptions_confirmees, 0)
        self.save(update_fields=["places_restantes"])

    def est_inscription_ouverte(self):
        return (
            self.statut == "actif"
            and self.est_public
            and self.places_restantes > 0
            and self.date_debut > timezone.now()
        )

class Inscription(models.Model):
    STATUTS = [
        ("en_attente", "En attente"),
        ("confirmee", "Confirmée"),
        ("annulee", "Annulée"),
    ]
    participant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    evenement = models.ForeignKey(Evenement, on_delete=models.CASCADE)
    statut = models.CharField(max_length=20, choices=STATUTS, default="en_attente")
    date_inscription = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ("participant", "evenement")
        ordering = ["-date_inscription"]

    def __str__(self):
        return f"{self.participant} - {self.evenement}"

    def peut_annuler(self):
        return self.evenement.date_debut - timezone.now() > timezone.timedelta(hours=24)

    @property
    def est_confirmee(self):
        return self.statut == "confirmee"


class Notification(models.Model):
    destinataire = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    evenement = models.ForeignKey(
        Evenement, on_delete=models.CASCADE, null=True, blank=True
    )
    message = models.TextField()
    est_lue = models.BooleanField(default=False)
    date_envoi = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_envoi"]

    def __str__(self):
        return self.message[:80]
