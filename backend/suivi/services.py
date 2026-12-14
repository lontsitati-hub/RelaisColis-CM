from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from colis.models import Colis
from .models import HistoriqueStatut


DELAI_CONSERVATION_JOURS = 15


def enregistrer_changement_statut(
    colis,
    ancien_statut,
    nouvel_statut,
    utilisateur=None,
    description=""
):
    """Enregistre un changement de statut."""

    if ancien_statut == nouvel_statut:
        return None

    return HistoriqueStatut.objects.create(
        colis=colis,
        ancien_statut=ancien_statut,
        nouveau_statut=nouvel_statut,
        modifie_par=utilisateur,
        description=description
    )


@transaction.atomic
def expirer_colis_si_necessaire(colis_id, maintenant=None):
    """Expire un colis si son délai de conservation est dépassé."""

    from depots.models import Depot

    colis = Colis.objects.select_for_update().get(pk=colis_id)

    if colis.statut != Colis.Statut.DEPOSE:
        return False

    try:
        depot = Depot.objects.get(colis=colis)
    except Depot.DoesNotExist:
        return False

    maintenant = maintenant or timezone.now()
    limite = maintenant - timedelta(days=DELAI_CONSERVATION_JOURS)

    if depot.date_depot > limite:
        return False

    ancien_statut = colis.statut

    colis.statut = Colis.Statut.EXPIRE
    colis.code_actif = False

    colis.save(update_fields=["statut", "code_actif"])

    enregistrer_changement_statut(
        colis=colis,
        ancien_statut=ancien_statut,
        nouvel_statut=colis.statut,
        utilisateur=None,
        description="Expiration automatique après 15 jours de conservation."
    )

    return True


def expirer_colis_en_retard(maintenant=None):
    """Recherche et expire tous les colis dont le délai est dépassé."""

    from depots.models import Depot

    maintenant = maintenant or timezone.now()
    limite = maintenant - timedelta(days=DELAI_CONSERVATION_JOURS)

    colis_ids = Depot.objects.filter(
        date_depot__lte=limite,
        colis__statut=Colis.Statut.DEPOSE
    ).values_list("colis_id", flat=True)

    nombre_expire = 0

    for colis_id in colis_ids:
        if expirer_colis_si_necessaire(colis_id, maintenant):
            nombre_expire += 1

    return nombre_expire


"""Garantir le non traitement d'un colis pour la deucième fois s'il a déja expiré ou retiré """