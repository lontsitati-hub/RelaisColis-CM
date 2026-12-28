from django.urls import path

from .views import RetournerColisView, StatistiquesView, SuiviColisView, TraiterExpiresView

urlpatterns = [
    path("colis/<int:colis_id>/suivi/", SuiviColisView.as_view(), name="suivi-colis"),
    path("colis/<int:colis_id>/retourner/", RetournerColisView.as_view(), name="colis-retourner"),
    path("traiter-expires/", TraiterExpiresView.as_view(), name="colis-traiter-expires"),
    path("statistiques/", StatistiquesView.as_view(), name="statistiques"),
]
