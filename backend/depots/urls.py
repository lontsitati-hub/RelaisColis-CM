from django.urls import path

from .views import DeposerColisView, RetirerColisView

urlpatterns = [
    path("colis/<int:colis_id>/deposer/", DeposerColisView.as_view(), name="colis-deposer"),
    path("colis/<int:colis_id>/retirer/", RetirerColisView.as_view(), name="colis-retirer"),
]
