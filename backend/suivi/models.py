from django.conf import settings
from django.db import models


class HistoriqueStatut(models.Model):
    """Trace une transition de statut d'un colis et son opérateur."""

    colis = models.ForeignKey(
        "colis.Colis",
        on_delete=models.PROTECT,
        related_name="historique_statuts",
    )
    ancien_statut = models.CharField(max_length=20, blank=True)
    nouveau_statut = models.CharField(max_length=20)
    operateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="changements_statut",
    )
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["cree_le", "pk"]
        verbose_name = "historique de statut"
        verbose_name_plural = "historiques de statut"

    def __str__(self):
        ancien = self.ancien_statut or "CREATION"
        return f"{self.colis.reference}: {ancien} -> {self.nouveau_statut}"
