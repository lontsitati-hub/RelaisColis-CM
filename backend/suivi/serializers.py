from django.utils import timezone
from rest_framework import serializers

from .models import HistoriqueStatut


class HistoriqueStatutSerializer(serializers.ModelSerializer):
    statut = serializers.CharField(source="nouveau_statut")
    date = serializers.SerializerMethodField()
    heure = serializers.SerializerMethodField()
    auteur = serializers.SerializerMethodField()

    class Meta:
        model = HistoriqueStatut
        fields = [
            "ancien_statut",
            "statut",
            "date",
            "heure",
            "auteur",
            "description",
        ]

    def get_date(self, obj):
        date_locale = timezone.localtime(obj.date_changement)
        return date_locale.strftime("%Y-%m-%d")

    def get_heure(self, obj):
        date_locale = timezone.localtime(obj.date_changement)
        return date_locale.strftime("%H:%M:%S")

    def get_auteur(self, obj):
        if obj.modifie_par:
            return obj.modifie_par.username

        return "Système"