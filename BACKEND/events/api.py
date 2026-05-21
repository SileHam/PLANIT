from rest_framework import viewsets

from .models import Evenement, Inscription
from .serializers import EvenementSerializer, InscriptionSerializer


class EvenementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Evenement.objects.filter(est_public=True).select_related("organisateur")
    serializer_class = EvenementSerializer


class InscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InscriptionSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Inscription.objects.none()
        if self.request.user.est_admin_role():
            return Inscription.objects.select_related("participant", "evenement")
        return Inscription.objects.filter(participant=self.request.user).select_related(
            "participant", "evenement"
        )
