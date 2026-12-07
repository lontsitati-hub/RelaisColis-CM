from django.contrib import admin

from .models import PointRelais


@admin.register(PointRelais)
class PointRelaisAdmin(admin.ModelAdmin):
    list_display = ("nom", "quartier", "capacite", "occupation", "actif", "responsable")
    list_filter = ("actif", "quartier", "ville")
    search_fields = ("nom", "quartier", "adresse", "repere")
