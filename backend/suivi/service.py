from .models import HistoriqueStatut


def enregistrer_changement_statut(
    colis,
    ancien_statut,
    nouvel_statut,
    utilisateur=None,
    description=""
):
    """
    Enregistre un changement de statut dans l'historique.
    """

    if ancien_statut == nouvel_statut:
        return None

    return HistoriqueStatut.objects.create(
        colis=colis,
        ancien_statut=ancien_statut,
        nouveau_statut=nouvel_statut,
        modifie_par=utilisateur,
        description=description
    )