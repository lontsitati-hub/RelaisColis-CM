"""Opérations de dépôt et de retrait d'un colis."""

from django.core.exceptions import ValidationError
from django.db import transaction

from colis.models import Colis
from relais.services import liberer_une_place, occuper_une_place
from suivi.services import (
    enregistrer_changement_statut,
    expirer_colis_si_necessaire,
)

from .models import Depot, Retrait, Retour
from .securite import codes_correspondent


@transaction.atomic
def deposer_colis(colis, operateur):
    """Confirme le dépôt d'un colis affecté à son relais."""

    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut != Colis.Statut.ENREGISTRE:
        raise ValidationError(
            "Ce colis n'est pas en attente de dépôt."
        )

    ancien_statut = colis.statut

    occuper_une_place(colis.relais)

    colis.statut = Colis.Statut.DEPOSE
    colis.code_actif = True
    colis.save(update_fields=["statut", "code_actif"])

    enregistrer_changement_statut(
        colis=colis,
        ancien_statut=ancien_statut,
        nouvel_statut=colis.statut,
        utilisateur=operateur,
        description="Dépôt du colis confirmé."
    )

    return Depot.objects.create(
        colis=colis,
        confirme_par=operateur
    )


def retirer_colis(colis, code_saisi, operateur):
    """Vérifie l'expiration avant de confirmer le retrait."""

    # Cette opération possède sa propre transaction.
    # L'expiration et son historique sont donc enregistrés
    # même si le retrait est ensuite refusé.
    expirer_colis_si_necessaire(colis.pk)

    colis.refresh_from_db(fields=["statut", "code_actif"])

    if colis.statut == Colis.Statut.EXPIRE:
        raise ValidationError(
            "Ce colis a expiré après 15 jours de conservation. "
            "Son retrait est interdit."
        )

    return _retirer_colis_transactionnel(
        colis, code_saisi, operateur
    )


@transaction.atomic
def _retirer_colis_transactionnel(colis, code_saisi, operateur):
    """Effectue le retrait dans une transaction sécurisée."""

    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut != Colis.Statut.DEPOSE:
        raise ValidationError(
            "Ce colis n'est pas disponible pour un retrait."
        )

    if (
        not colis.code_actif
        or not codes_correspondent(code_saisi, colis.code_retrait)
    ):
        raise ValidationError("Code de retrait invalide.")

    ancien_statut = colis.statut

    liberer_une_place(colis.relais)

    colis.statut = Colis.Statut.RETIRE
    colis.code_actif = False
    colis.save(update_fields=["statut", "code_actif"])

    enregistrer_changement_statut(
        colis=colis,
        ancien_statut=ancien_statut,
        nouvel_statut=colis.statut,
        utilisateur=operateur,
        description="Retrait du colis confirmé."
    )

    return Retrait.objects.create(
        colis=colis,
        confirme_par=operateur
    )

@transaction.atomic
def retourner_colis(colis, operateur):
    """Confirme le retour à l'expéditeur d'un colis expiré."""

    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut != Colis.Statut.EXPIRE:
        raise ValidationError(
            "Seuls les colis expirés peuvent être retournés."
        )

    if Retour.objects.filter(colis=colis).exists():
        raise ValidationError(
            "Ce colis a déjà été retourné."
        )

    ancien_statut = colis.statut

    # Libération de la place réellement occupée par le colis.
    liberer_une_place(colis.relais)

    colis.statut = Colis.Statut.RETOURNE
    colis.code_actif = False

    colis.save(update_fields=["statut", "code_actif"])

    enregistrer_changement_statut(
        colis=colis,
        ancien_statut=ancien_statut,
        nouvel_statut=colis.statut,
        utilisateur=operateur,
        description="Retour du colis à son expéditeur confirmé."
    )

    return Retour.objects.create(
        colis=colis,
        confirme_par=operateur
    )
