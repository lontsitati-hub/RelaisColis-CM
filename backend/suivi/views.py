from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import UserRole
from accounts.permissions import IsManager
from colis.models import Colis
from colis.serializers import ColisSerializer
from relais.models import PointRelais

from .models import HistoriqueStatut
from .serializers import HistoriqueStatutSerializer
from .services import expirer_colis, retourner_colis


def _message_erreur(exc):
    if hasattr(exc, "message"):
        return exc.message
    if hasattr(exc, "messages") and exc.messages:
        return exc.messages[0]
    return str(exc)


class SuiviColisView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, colis_id):
        colis = get_object_or_404(Colis, pk=colis_id)
        user = request.user
        autorise = user.role in (UserRole.ADMIN, UserRole.MANAGER)
        autorise = autorise or (
            user.role == UserRole.CLIENT and colis.client_id == user.id
        )
        autorise = autorise or (
            user.role == UserRole.RELAY_MANAGER
            and colis.relais.responsable_id == user.id
        )
        if not autorise:
            return Response(
                {"detail": "Vous ne pouvez pas consulter ce suivi."},
                status=status.HTTP_403_FORBIDDEN,
            )

        historique = HistoriqueStatut.objects.filter(colis=colis).select_related(
            "operateur"
        )
        return Response(
            {
                "data": {
                    "colis": colis.id,
                    "reference": colis.reference,
                    "statut": colis.statut,
                    "historique": HistoriqueStatutSerializer(
                        historique, many=True
                    ).data,
                }
            }
        )


class StatistiquesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role not in (
            UserRole.ADMIN,
            UserRole.MANAGER,
            UserRole.RELAY_MANAGER,
        ):
            return Response(
                {"detail": "Vous ne pouvez pas consulter les statistiques."},
                status=status.HTTP_403_FORBIDDEN,
            )

        relais = PointRelais.objects.all()
        colis = Colis.objects.all()
        if user.role == UserRole.RELAY_MANAGER:
            relais = relais.filter(responsable=user)
            colis = colis.filter(relais__responsable=user)

        par_statut = {
            item["statut"]: item["total"]
            for item in colis.values("statut").annotate(total=Count("id"))
        }
        occupation = relais.aggregate(
            capacite=Sum("capacite"), occupation=Sum("occupation")
        )
        capacite = occupation["capacite"] or 0
        occupees = occupation["occupation"] or 0

        return Response(
            {
                "data": {
                    "colis_total": colis.count(),
                    "colis_par_statut": par_statut,
                    "colis_retires": par_statut.get(Colis.Statut.RETIRE, 0),
                    "relais_total": relais.count(),
                    "capacite_totale": capacite,
                    "occupation_totale": occupees,
                    "places_disponibles": capacite - occupees,
                }
            }
        )


class TraiterExpiresView(APIView):
    """POST /api/traiter-expires/ — le tableau de bord gestionnaire du
    point 8 du cahier des charges : marque EXPIRE tout colis DEPOSE dont la
    date limite de retrait est dépassée. Action groupée et idempotente :
    un colis déjà traité ne réapparaît plus dans les candidats suivants.
    """

    permission_classes = [IsManager]

    def post(self, request):
        candidats = Colis.objects.filter(
            statut=Colis.Statut.DEPOSE,
            date_limite_retrait__lt=timezone.now(),
        )

        traites = []
        for colis in candidats:
            expirer_colis(colis, request.user)
            traites.append(colis.id)

        return Response({"data": {"traites": len(traites), "colis": traites}})


class RetournerColisView(APIView):
    """POST /api/colis/{id}/retourner/ — confirme le retour d'un colis expiré
    et libère sa place au relais. Étape distincte de l'expiration : un colis
    expiré peut rester visible le temps que la logistique du retour
    s'organise avant que la place ne soit réellement libérée.
    """

    permission_classes = [IsManager]

    def post(self, request, colis_id):
        colis = get_object_or_404(Colis, pk=colis_id)

        try:
            retourner_colis(colis, request.user)
        except DjangoValidationError as exc:
            raise DRFValidationError(_message_erreur(exc))

        colis.refresh_from_db()
        return Response({"data": ColisSerializer(colis, context={"request": request}).data})
