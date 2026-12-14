from rest_framework import serializers

from .models import HistoriqueStatut


class HistoriqueStatutSerializer(serializers.ModelSerializer):
    operateur_username = serializers.CharField(
        source="operateur.username", read_only=True, allow_null=True
    )

    class Meta:
        model = HistoriqueStatut
        fields = [
            "id",
            "ancien_statut",
            "nouveau_statut",
            "operateur",
            "operateur_username",
            "cree_le",
        ]
        read_only_fields = fields
