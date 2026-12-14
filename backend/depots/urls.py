from django.urls import path

from .views import (
    DeposerColisView,
    RetirerColisView,
    RetournerColisView,
    StatistiquesDashboardView,
)

urlpatterns = [
    path(
        "colis/<int:colis_id>/deposer/",
        DeposerColisView.as_view(),
        name="colis-deposer"
    ),
    path(
        "colis/<int:colis_id>/retirer/",
        RetirerColisView.as_view(),
        name="colis-retirer"
    ),
    path(
        "colis/<int:colis_id>/retourner/",
        RetournerColisView.as_view(),
        name="colis-retourner"
    ),
    path(
        "statistiques/",
        StatistiquesDashboardView.as_view(),
        name="statistiques-dashboard"
    ),
]
