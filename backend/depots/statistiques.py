from django.db.models import Count

from accounts.models import UserRole
from colis.models import Colis
from relais.models import PointRelais


def obtenir_statistiques(utilisateur):
    """Retourne les statistiques selon le rôle de l'utilisateur."""

    relais_queryset = PointRelais.objects.all()
    colis_queryset = Colis.objects.all()

    if utilisateur.role == UserRole.RELAY_MANAGER:
        relais_queryset = relais_queryset.filter(
            responsable=utilisateur
        )

        colis_queryset = colis_queryset.filter(
            relais__responsable=utilisateur
        )

    statistiques_colis = colis_queryset.aggregate(
        total=Count("id")
    )

    return {
        "colis": {
            "total": statistiques_colis["total"],
            "enregistres": colis_queryset.filter(
                statut=Colis.Statut.ENREGISTRE
            ).count(),
            "deposes": colis_queryset.filter(
                statut=Colis.Statut.DEPOSE
            ).count(),
            "retires": colis_queryset.filter(
                statut=Colis.Statut.RETIRE
            ).count(),
            "expires": colis_queryset.filter(
                statut=Colis.Statut.EXPIRE
            ).count(),
            "retournes": colis_queryset.filter(
                statut=Colis.Statut.RETOURNE
            ).count(),
        },
        "relais": [
            {
                "id": relais.id,
                "nom": relais.nom,
                "capacite": relais.capacite,
                "occupation": relais.occupation,
                "places_disponibles": (
                    relais.capacite - relais.occupation
                ),
                "taux_occupation": round(
                    relais.occupation / relais.capacite * 100, 2
                ) if relais.capacite else 0,
            }
            for relais in relais_queryset
        ],
    }