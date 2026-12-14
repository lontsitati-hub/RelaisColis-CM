from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from colis.models import Colis
from relais.services import liberer_une_place

from .models import HistoriqueStatut


def enregistrer_changement(colis, ancien_statut, nouveau_statut, operateur=None):
    """Enregistre une transition métier dans la transaction appelante."""
    if not nouveau_statut:
        raise ValidationError("Le nouveau statut est obligatoire.")
    if ancien_statut == nouveau_statut:
        raise ValidationError("Le nouveau statut doit être différent de l'ancien.")

    return HistoriqueStatut.objects.create(
        colis=colis,
        ancien_statut=ancien_statut or "",
        nouveau_statut=nouveau_statut,
        operateur=operateur,
    )


@transaction.atomic
def expirer_colis(colis, operateur=None):
    """Marque comme expiré un colis déposé dont la date limite est dépassée."""
    colis = Colis.objects.select_for_update().get(pk=colis.pk)
    if not colis.est_expire:
        raise ValidationError("Ce colis n'est pas encore expiré.")

    ancien_statut = colis.statut
    colis.statut = Colis.Statut.EXPIRE
    colis.code_actif = False
    colis.save(update_fields=["statut", "code_actif"])
    return enregistrer_changement(colis, ancien_statut, colis.statut, operateur)


@transaction.atomic
def retourner_colis(colis, operateur=None):
    """Retourne un colis expiré et libère la place du point relais."""
    colis = Colis.objects.select_for_update().get(pk=colis.pk)
    if colis.statut != Colis.Statut.EXPIRE:
        raise ValidationError("Seul un colis expiré peut être retourné.")

    ancien_statut = colis.statut
    liberer_une_place(colis.relais)
    colis.statut = Colis.Statut.RETOURNE
    colis.save(update_fields=["statut"])
    return enregistrer_changement(colis, ancien_statut, colis.statut, operateur)
