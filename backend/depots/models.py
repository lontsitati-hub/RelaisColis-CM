"""Modèles du module dépôt / retrait.

Le sujet liste `Depot`, `CodeRetrait` et `Retrait` comme entités distinctes.
Le module `colis` (Pool) a choisi d'intégrer le code de retrait directement
dans `Colis` (`code_retrait`, `code_actif`) plutôt que d'en faire une table à
part : ce choix est documenté et assumé dans
`docs/contrat-depot-retrait.md`, pas dupliqué ici.

`Depot` et `Retrait` restent des entités à part entière : ce sont les
événements opérationnels (qui a confirmé, à quelle date), distincts du colis
lui-même. Chacun est en relation un-à-un avec le colis, puisqu'un colis n'est
déposé et retiré qu'une seule fois dans son cycle de vie.
"""

from django.conf import settings
from django.db import models

from colis.models import Colis


class Depot(models.Model):
    """Confirmation du dépôt d'un colis dans son point relais."""

    colis = models.OneToOneField(Colis, on_delete=models.PROTECT, related_name="depot")
    confirme_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="depots_confirmes",
        help_text="Responsable de relais (ou administrateur) ayant confirmé le dépôt.",
    )
    date_depot = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "dépôt"
        ordering = ["-date_depot"]

    def __str__(self):
        return f"Dépôt de {self.colis.reference}"


class Retrait(models.Model):
    """Confirmation du retrait d'un colis par son client."""

    colis = models.OneToOneField(Colis, on_delete=models.PROTECT, related_name="retrait")
    confirme_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="retraits_confirmes",
        help_text="Responsable de relais (ou administrateur) ayant validé le retrait.",
    )
    date_retrait = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "retrait"
        ordering = ["-date_retrait"]

    def __str__(self):
        return f"Retrait de {self.colis.reference}"

class Retour(models.Model):
    """Confirmation du retour d'un colis expiré vers son expéditeur."""

    colis = models.OneToOneField(
        Colis,
        on_delete=models.PROTECT,
        related_name="retour"
    )

    confirme_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="retours_confirmes"
    )

    date_retour = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "retour"
        ordering = ["-date_retour"]

    def __str__(self):
        return f"Retour de {self.colis.reference}"
