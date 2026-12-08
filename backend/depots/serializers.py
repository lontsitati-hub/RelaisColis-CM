from rest_framework import serializers

from .models import Depot, Retrait


class DepotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Depot
        fields = ("id", "colis", "confirme_par", "date_depot")
        read_only_fields = fields


class RetraitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Retrait
        fields = ("id", "colis", "confirme_par", "date_retrait")
        read_only_fields = fields


class RetraitEntreeSerializer(serializers.Serializer):
    """Corps de la requête POST /api/colis/{id}/retirer/."""

    code = serializers.CharField(max_length=32, allow_blank=False, trim_whitespace=False)
