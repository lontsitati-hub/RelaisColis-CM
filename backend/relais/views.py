from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import UserRole
from accounts.permissions import IsManager

from .models import PointRelais
from .serializers import PointRelaisSerializer


ROLES_GESTION = (UserRole.ADMIN, UserRole.MANAGER)


class PointRelaisViewSet(viewsets.ModelViewSet):
    """CRUD des points relais.

    - Tout utilisateur connecté peut consulter et rechercher les relais.
    - Seuls l'administrateur et le gestionnaire peuvent créer ou modifier.

    Filtre disponible sur la liste :
    - ?inclure_inactifs=true  (gestionnaires seulement) voir aussi les relais inactifs
    """

    serializer_class = PointRelaisSerializer
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsManager()]

    def get_queryset(self):
        queryset = PointRelais.objects.all()
        params = self.request.query_params
        est_gestionnaire = self.request.user.role in ROLES_GESTION

        # Un client ne voit jamais un relais inactif.
        if not (est_gestionnaire and params.get("inclure_inactifs") == "true"):
            queryset = queryset.actifs()

        return queryset

    # Les réponses suivent le format {"data": ...} déjà utilisé par /api/auth/me/.
    def list(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response({"data": serializer.data})

    def retrieve(self, request, *args, **kwargs):
        return Response({"data": self.get_serializer(self.get_object()).data})

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        return Response({"data": response.data}, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response({"data": response.data})
