from rest_framework import serializers

from .models import PointRelais


class PointRelaisSerializer(serializers.ModelSerializer):
    places_disponibles = serializers.IntegerField(read_only=True)
    est_disponible = serializers.BooleanField(read_only=True)

    class Meta:
        model = PointRelais
        fields = (
            "id",
            "nom",
            "adresse",
            "quartier",
            "ville",
            "repere",
            "horaires",
            "telephone",
            "capacite",
            "occupation",
            "places_disponibles",
            "est_disponible",
            "actif",
            "responsable",
        )
        # L'occupation change seulement lors des dépôts et retraits, pas à la main.
        read_only_fields = ("occupation",)

    def validate_capacite(self, value):
        if value <= 0:
            raise serializers.ValidationError("La capacité doit être strictement positive.")
        if self.instance is not None and value < self.instance.occupation:
            raise serializers.ValidationError(
                "La capacité ne peut pas être inférieure à l'occupation actuelle."
            )
        return value
