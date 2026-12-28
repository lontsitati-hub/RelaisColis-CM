from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.models import UserRole

from .models import Colis

User = get_user_model()


class ColisSerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=UserRole.CLIENT), required=False
    )

    class Meta:
        model = Colis
        fields = ["id", "reference", "code_retrait", "statut",
                  "client", "relais", "cree_le", "date_limite_retrait"]
        read_only_fields = ["reference", "code_retrait", "statut", "cree_le",
                            "date_limite_retrait"]

    def validate_relais(self, relais):
        if not relais.actif:
            raise serializers.ValidationError("Ce point relais est inactif.")
        if not relais.est_disponible:
            raise serializers.ValidationError(
                "Ce point relais est complet, choisissez-en un autre."
            )
        return relais

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        # Le code de retrait n'est visible que par le client lui-même.
        if request is None or request.user.role != UserRole.CLIENT:
            data.pop("code_retrait", None)
        return data