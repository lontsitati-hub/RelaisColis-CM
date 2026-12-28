from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError

from accounts.models import UserRole
from accounts.permissions import IsClient, IsCourier, IsManager, IsRelayManager

from .models import Colis
from .serializers import ColisSerializer


class ColisViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                   mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = ColisSerializer

    def get_permissions(self):
        if self.action == "create":
            classes = [IsClient | IsManager]
        else:
            classes = [IsClient | IsManager | IsRelayManager | IsCourier]
        return [permission() for permission in classes]

    def get_queryset(self):
        qs = Colis.objects.select_related("relais", "client")
        user = self.request.user
        if user.role == UserRole.CLIENT:
            return qs.filter(client=user)
        if user.role == UserRole.RELAY_MANAGER:
            return qs.filter(relais__responsable=user)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == UserRole.CLIENT:
            serializer.save(client=user)
        elif "client" in serializer.validated_data:
            serializer.save()
        else:
            raise ValidationError({"client": "Ce champ est requis."})