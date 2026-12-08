import secrets
import string

from django.conf import settings
from django.db import models

ALPHABET = string.ascii_uppercase + string.digits


def generer_reference():
    return "RC-" + secrets.token_hex(4).upper()


def generer_code():
    return "".join(secrets.choice(ALPHABET) for _ in range(6))


class Colis(models.Model):
    class Statut(models.TextChoices):
        # DEPOSE et RETIRE sont ajoutés par le module `depots` (workflow de
        # dépôt et de retrait). EXPIRE et RETOURNE seront ajoutés par le
        # module `suivi` : voir docs/contrat-depot-retrait.md.
        ENREGISTRE = "ENREGISTRE", "Enregistré"
        DEPOSE = "DEPOSE", "Déposé"
        RETIRE = "RETIRE", "Retiré"

    reference = models.CharField(max_length=20, unique=True, editable=False)
    code_retrait = models.CharField(max_length=12, unique=True, editable=False)
    code_actif = models.BooleanField(default=False)
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.ENREGISTRE
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="colis"
    )
    relais = models.ForeignKey(
        "relais.PointRelais", on_delete=models.PROTECT, related_name="colis"
    )
    cree_le = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def _valeur_unique(champ, generateur):
        while True:
            valeur = generateur()
            if not Colis.objects.filter(**{champ: valeur}).exists():
                return valeur

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = self._valeur_unique("reference", generer_reference)
        if not self.code_retrait:
            self.code_retrait = self._valeur_unique("code_retrait", generer_code)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.reference