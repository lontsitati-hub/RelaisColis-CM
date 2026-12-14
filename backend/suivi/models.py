from django.conf import settings
from django.db import models


class HistoriqueStatut(models.Model):
    colis = models.ForeignKey(
        "colis.Colis",
        on_delete=models.PROTECT,
        related_name="historique_statuts"
    )

    ancien_statut = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    nouveau_statut = models.CharField(max_length=20)

    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="modifications_statuts"
    )

    description = models.TextField(blank=True)

    date_changement = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_changement"]
        verbose_name = "Historique de statut"
        verbose_name_plural = "Historiques des statuts"

    def __str__(self):
        return (
            f"{self.colis.reference} : "
            f"{self.ancien_statut or 'Création'} "
            f"→ {self.nouveau_statut}"
        )