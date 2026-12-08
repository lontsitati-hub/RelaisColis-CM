"""Habilitation de l'opérateur qui confirme un dépôt ou un retrait.

Règle métier : « Seul le responsable autorisé confirme le retrait ». Il ne
suffit donc pas d'avoir le rôle `RELAY_MANAGER` ; il faut être le responsable
**du relais où le colis est stocké**. Un responsable du relais de Bonapriso ne
peut pas valider un retrait au relais d'Akwa.

L'administrateur reste autorisé, pour pouvoir débloquer un incident lorsque le
responsable d'un relais est absent.
"""

from rest_framework.permissions import BasePermission

from accounts.models import UserRole


ROLES_OPERATEURS = (UserRole.ADMIN, UserRole.RELAY_MANAGER)


def est_responsable_du_relais(user, relais):
    """Indique si `user` peut opérer sur `relais`.

    `relais` peut être une instance de `PointRelais` ou `None` (colis sans
    relais affecté) ; dans ce dernier cas seul l'administrateur est autorisé.
    """
    if not (user and user.is_authenticated):
        return False

    if user.role == UserRole.ADMIN:
        return True

    if user.role != UserRole.RELAY_MANAGER or relais is None:
        return False

    # `responsable_id` évite une requête supplémentaire vers la table des users.
    return getattr(relais, "responsable_id", None) == user.pk


class EstResponsableDuRelais(BasePermission):
    """Permission DRF pour les endpoints de dépôt et de retrait.

    `has_permission` écarte tout de suite les rôles qui n'ont rien à faire ici
    (client, livreur, gestionnaire) ; `has_object_permission` vérifie ensuite le
    relais précis du colis concerné.
    """

    message = "Vous n'êtes pas responsable de ce point relais."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in ROLES_OPERATEURS)

    def has_object_permission(self, request, view, obj):
        # `obj` est un `Colis` (champ `relais`) dans les endpoints réels ; on
        # accepte aussi un `PointRelais` directement pour tester la règle
        # isolément, sans dépendre du module `colis`.
        relais = getattr(obj, "relais", obj)
        return est_responsable_du_relais(request.user, relais)
