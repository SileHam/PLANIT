from django.urls import path

from .views import (
    ConnexionView,
    DeconnexionView,
    creer_utilisateur,
    inscription,
    modifier_utilisateur,
    profil,
    supprimer_utilisateur,
    utilisateurs,
)

app_name = "accounts"

urlpatterns = [
    path("inscription/", inscription, name="inscription"),
    path("connexion/", ConnexionView.as_view(), name="connexion"),
    path("deconnexion/", DeconnexionView.as_view(), name="deconnexion"),
    path("profil/", profil, name="profil"),
    path("utilisateurs/", utilisateurs, name="utilisateurs"),
    path("utilisateurs/creer/", creer_utilisateur, name="creer_utilisateur"),
    path("utilisateurs/<int:pk>/modifier/", modifier_utilisateur, name="modifier_utilisateur"),
    path("utilisateurs/<int:pk>/supprimer/", supprimer_utilisateur, name="supprimer_utilisateur"),
]
