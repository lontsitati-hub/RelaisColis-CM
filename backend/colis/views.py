from django.db import transaction

from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from accounts.models import UserRole
from accounts.permissions import IsClient, IsManager, IsRelayManager

from suivi.models import HistoriqueStatut
from suivi.serializers import HistoriqueStatutSerializer
from suivi.services import enregistrer_changement_statut

from .models import Colis
from .serializers import ColisSerializer


class ColisViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    serializer_class = ColisSerializer

    def get_permissions(self):
        if self.action == "create":
            classes = [IsClient | IsManager]
        else:
            classes = [IsClient | IsManager | IsRelayManager]

        return [permission() for permission in classes]

    def get_queryset(self):
        qs = Colis.objects.select_related("relais", "client")
        user = self.request.user

        if user.role == UserRole.CLIENT:
            return qs.filter(client=user)

        if user.role == UserRole.RELAY_MANAGER:
            return qs.filter(relais__responsable=user)

        return qs

    @transaction.atomic
    def perform_create(self, serializer):
        user = self.request.user

        if user.role == UserRole.CLIENT:
            colis = serializer.save(client=user)

        elif "client" in serializer.validated_data:
            colis = serializer.save()

        else:
            raise ValidationError({
                "client": "Ce champ est requis."
            })

        enregistrer_changement_statut(
            colis=colis,
            ancien_statut=None,
            nouvel_statut=colis.statut,
            utilisateur=user,
            description="Création du colis."
        )

    @action(
        detail=True,
        methods=["get"],
        url_path="historique"
    )
    def historique(self, request, pk=None):
        colis = self.get_object()

        historique = HistoriqueStatut.objects.filter(
            colis=colis
        ).select_related(
            "modifie_par"
        ).order_by(
            "date_changement",
            "id"
        )

        serializer = HistoriqueStatutSerializer(
            historique,
            many=True
        )

        return Response({
            "colis": colis.reference,
            "historique": serializer.data
        })