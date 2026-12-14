"""Endpoints de confirmation du dépôt et du retrait d'un colis.

Les deux vues partagent la même permission (`EstResponsableDuRelais`) : seul
le responsable du relais où le colis est stocké, ou un administrateur, peut
confirmer un dépôt ou un retrait. Les erreurs métier (`ValidationError` levée
par `depots.services`) sont traduites en réponse 400 ; une permission refusée
produit un 403 ; un colis introuvable produit un 404 (comportement standard
de `get_object_or_404`).
"""

from rest_framework.exceptions import PermissionDenied
from accounts.models import UserRole
from .statistiques import obtenir_statistiques
from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from colis.models import Colis

from .permissions import EstResponsableDuRelais
from .serializers import DepotSerializer, RetraitEntreeSerializer, RetraitSerializer
from .services import deposer_colis, retirer_colis, retourner_colis


def _message_erreur(exc):
    """Extrait un message lisible d'une `django.core.exceptions.ValidationError`."""
    if hasattr(exc, "message"):
        return exc.message
    if hasattr(exc, "messages") and exc.messages:
        return exc.messages[0]
    return str(exc)


def _colis_ou_404(colis_id):
    return get_object_or_404(Colis.objects.select_related("relais"), pk=colis_id)


class DeposerColisView(APIView):
    """POST /api/colis/{id}/deposer/ — confirme le dépôt d'un colis."""

    permission_classes = [IsAuthenticated, EstResponsableDuRelais]

    def post(self, request, colis_id):
        colis = _colis_ou_404(colis_id)
        self.check_object_permissions(request, colis)

        try:
            depot = deposer_colis(colis, request.user)
        except DjangoValidationError as exc:
            raise DRFValidationError(_message_erreur(exc))

        return Response({"data": DepotSerializer(depot).data}, status=status.HTTP_201_CREATED)


class RetirerColisView(APIView):
    """POST /api/colis/{id}/retirer/ — valide le code et confirme le retrait."""

    permission_classes = [IsAuthenticated, EstResponsableDuRelais]

    def post(self, request, colis_id):
        colis = _colis_ou_404(colis_id)
        self.check_object_permissions(request, colis)

        entree = RetraitEntreeSerializer(data=request.data)
        entree.is_valid(raise_exception=True)

        try:
            retrait = retirer_colis(colis, entree.validated_data["code"], request.user)
        except DjangoValidationError as exc:
            raise DRFValidationError(_message_erreur(exc))

        return Response({"data": RetraitSerializer(retrait).data})

class RetournerColisView(APIView):
    """POST /api/colis/{id}/retourner/ — confirme le retour à l'expéditeur."""

    permission_classes = [IsAuthenticated, EstResponsableDuRelais]

    def post(self, request, colis_id):
        colis = _colis_ou_404(colis_id)
        self.check_object_permissions(request, colis)

        try:
            retour = retourner_colis(colis, request.user)

        except DjangoValidationError as exc:
            raise DRFValidationError(_message_erreur(exc))

        return Response(
            {
                "message": "Retour du colis confirmé.",
                "data": {
                    "id": retour.id,
                    "colis": retour.colis.reference,
                    "statut": retour.colis.statut,
                    "confirme_par": retour.confirme_par.username,
                    "date_retour": retour.date_retour,
                }
            },
            status=status.HTTP_201_CREATED
        )

class StatistiquesDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = request.user.role

        if role not in [UserRole.ADMIN, UserRole.RELAY_MANAGER]:
            raise PermissionDenied(
                "Vous n'avez pas accès au tableau de bord."
            )

        statistiques = obtenir_statistiques(request.user)

        return Response(
            statistiques,
            status=status.HTTP_200_OK
        )