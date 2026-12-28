from django.urls import path

from .views import ConfirmerLivraisonView, DeposerColisView, RetirerColisView

urlpatterns = [
    path("colis/<int:colis_id>/confirmer-livraison/", ConfirmerLivraisonView.as_view(), name="colis-confirmer-livraison"),
    path("colis/<int:colis_id>/deposer/", DeposerColisView.as_view(), name="colis-deposer"),
    path("colis/<int:colis_id>/retirer/", RetirerColisView.as_view(), name="colis-retirer"),
]
