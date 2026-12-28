"""Opérations de dépôt et de retrait d'un colis.

Chaque fonction s'exécute dans sa propre transaction (`transaction.atomic`) et
verrouille la ligne du colis (`select_for_update`) pour éviter qu'un dépôt et
un retrait concurrents sur le même colis ne se chevauchent. La capacité du
relais est gérée exclusivement par `relais.services`
(`occuper_une_place` / `liberer_une_place`) : ce module ne touche jamais au
champ `occupation` directement.

Ces fonctions lèvent `django.core.exceptions.ValidationError` pour toute
règle métier violée ; la vue les traduit en réponse HTTP 400. Ce choix est
cohérent avec `relais.services`, qui lève la même exception.
"""

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from colis.models import Colis
from relais.services import liberer_une_place, occuper_une_place
from suivi.services import enregistrer_changement

from .models import Depot, Retrait
from .securite import codes_correspondent


@transaction.atomic
def confirmer_livraison(colis, operateur):
    """Confirme qu'un livreur a amené physiquement le colis au relais.

    Étape facultative et purement informative : elle ne conditionne pas
    `deposer_colis`, qui reste utilisable directement depuis ENREGISTRE si
    aucun livreur n'est passé par l'application (cas par défaut du sujet,
    où le dépôt physique n'est pas tracé). Elle sert seulement à donner au
    responsable une visibilité supplémentaire avant sa propre confirmation.
    """
    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut != Colis.Statut.ENREGISTRE:
        raise ValidationError("Ce colis n'est pas en attente de livraison.")

    ancien_statut = colis.statut
    colis.statut = Colis.Statut.EN_LIVRAISON
    colis.save(update_fields=["statut"])
    enregistrer_changement(colis, ancien_statut, colis.statut, operateur)
    return colis


@transaction.atomic
def deposer_colis(colis, operateur):
    """Confirme le dépôt d'un colis déjà affecté à son relais.

    Refuse un colis qui n'est pas au statut ENREGISTRE ou EN_LIVRAISON (déjà
    déposé, déjà retiré) et répercute le refus de
    `relais.services.occuper_une_place` si le relais est complet ou inactif.
    Le code de retrait devient utilisable seulement à partir d'ici : il
    existait depuis la création du colis, mais `code_actif` restait à `False`
    jusqu'au dépôt confirmé.
    """
    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut not in (Colis.Statut.ENREGISTRE, Colis.Statut.EN_LIVRAISON):
        raise ValidationError("Ce colis n'est pas en attente de dépôt.")

    ancien_statut = colis.statut
    occuper_une_place(colis.relais)

    colis.statut = Colis.Statut.DEPOSE
    colis.code_actif = True
    colis.date_limite_retrait = timezone.now() + timedelta(
        days=settings.COLIS_DELAI_RETRAIT_JOURS
    )
    colis.save(update_fields=["statut", "code_actif", "date_limite_retrait"])
    enregistrer_changement(colis, ancien_statut, colis.statut, operateur)

    return Depot.objects.create(colis=colis, confirme_par=operateur)


@transaction.atomic
def retirer_colis(colis, code_saisi, operateur):
    """Valide le code de retrait puis confirme le retrait du colis.

    Le statut est vérifié avant le code : un colis qui n'est pas encore
    déposé, ou déjà retiré, est refusé avec un message explicite plutôt que
    d'être confondu avec un code erroné. Le code est ensuite comparé en temps
    constant (`depots.securite.codes_correspondent`) et invalidé dans la même
    transaction que le retrait : si le retrait échoue après coup, le code
    reste utilisable.
    """
    colis = Colis.objects.select_for_update().get(pk=colis.pk)

    if colis.statut != Colis.Statut.DEPOSE:
        raise ValidationError("Ce colis n'est pas disponible pour un retrait.")

    if colis.est_expire:
        raise ValidationError("Ce colis est expiré et ne peut plus être retiré.")

    if not colis.code_actif or not codes_correspondent(code_saisi, colis.code_retrait):
        raise ValidationError("Code de retrait invalide.")

    ancien_statut = colis.statut
    liberer_une_place(colis.relais)

    colis.statut = Colis.Statut.RETIRE
    colis.code_actif = False
    colis.save(update_fields=["statut", "code_actif"])
    enregistrer_changement(colis, ancien_statut, colis.statut, operateur)

    return Retrait.objects.create(colis=colis, confirme_par=operateur)
