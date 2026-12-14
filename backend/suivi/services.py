from django.core.exceptions import ValidationError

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
