from django.urls import path

from .views import StatistiquesView, SuiviColisView

urlpatterns = [
    path("colis/<int:colis_id>/suivi/", SuiviColisView.as_view(), name="suivi-colis"),
    path("statistiques/", StatistiquesView.as_view(), name="statistiques"),
]
