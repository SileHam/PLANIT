from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLES = [
        ("participant", "Participant"),
        ("organisateur", "Organisateur"),
        ("admin", "Administrateur"),
    ]

    role = models.CharField(max_length=20, choices=ROLES, default="participant")
    telephone = models.CharField(max_length=15, blank=True)
    photo = models.ImageField(upload_to="avatars/", blank=True)

    def est_organisateur(self):
        return self.role == "organisateur"

    def est_participant(self):
        return self.role == "participant"

    def est_admin_role(self):
        return self.role == "admin" or self.is_staff or self.is_superuser
