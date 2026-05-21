from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from .api import EvenementViewSet, InscriptionViewSet

app_name = "events"

router = DefaultRouter()
router.register("evenements", EvenementViewSet, basename="api-evenements")
router.register("inscriptions", InscriptionViewSet, basename="api-inscriptions")

urlpatterns = [
    path("", views.index, name="index"),
    path("api/", include(router.urls)),
    path("notifications/lire/", views.marquer_notifications_lues, name="notifications_lire"),
    path("evenements/<int:pk>/", views.detail_evenement, name="detail"),
    path("evenements/creer/", views.creer_evenement, name="creer"),
    path("evenements/<int:pk>/modifier/", views.modifier_evenement, name="modifier"),
    path("evenements/<int:pk>/supprimer/", views.supprimer_evenement, name="supprimer"),
    path("evenements/<int:pk>/inscrire/", views.inscrire_evenement, name="inscrire"),
    path("inscriptions/<int:pk>/annuler/", views.annuler_inscription, name="annuler_inscription"),
    path("mes-inscriptions/", views.mes_inscriptions, name="mes_inscriptions"),
    path("organisateur/dashboard/", views.dashboard_organisateur, name="dashboard_organisateur"),
    path("organisateur/<int:pk>/inscrits/", views.liste_inscrits, name="liste_inscrits"),
    path("organisateur/<int:pk>/export-excel/", views.export_excel, name="export_excel"),
    path("organisateur/<int:pk>/export-pdf/", views.export_pdf, name="export_pdf"),
    path("registration/<int:pk>/confirm/", views.confirmer_inscription, name="registration_confirm"),
    path("registration/<int:pk>/cancel/", views.annuler_inscription_staff, name="registration_cancel"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
]
