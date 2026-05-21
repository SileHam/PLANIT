from django.contrib import admin

from .models import Evenement, Inscription, Notification


@admin.register(Evenement)
class EvenementAdmin(admin.ModelAdmin):
    list_display = (
        "titre",
        "categorie",
        "organisateur",
        "date_debut",
        "lieu",
        "places_restantes",
        "statut",
    )
    list_filter = ("statut", "est_public", "categorie", "date_debut")
    search_fields = ("titre", "lieu", "description", "organisateur__username")


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ("participant", "evenement", "statut", "date_inscription")
    list_filter = ("statut", "date_inscription")
    search_fields = ("participant__username", "evenement__titre")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("destinataire", "evenement", "est_lue", "date_envoi")
    list_filter = ("est_lue", "date_envoi")
    search_fields = ("destinataire__username", "message")
