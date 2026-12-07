from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F


class PointRelaisQuerySet(models.QuerySet):
    """Requêtes réutilisables sur les points relais."""

    def actifs(self):
        """Relais ouverts au public (les relais désactivés sont exclus)."""
        return self.filter(actif=True)

    def disponibles(self):
        """Relais actifs qui ont encore au moins une place libre."""
        return self.actifs().filter(occupation__lt=F("capacite"))

    def par_quartier(self, quartier):
        """Recherche insensible à la casse : "akwa" trouve "Akwa"."""
        return self.filter(quartier__icontains=quartier.strip())


class PointRelais(models.Model):
    """Lieu où un colis est déposé puis retiré par le client."""

    nom = models.CharField(max_length=120, unique=True)
    adresse = models.CharField(max_length=255)
    quartier = models.CharField(max_length=100, db_index=True)
    ville = models.CharField(max_length=100, default="Douala")
    repere = models.CharField(
        "repère",
        max_length=255,
        blank=True,
        help_text="Point de repère pour trouver le relais (ex. : face à la pharmacie).",
    )
    horaires = models.CharField(max_length=255, help_text="Ex. : Lun-Sam 8h-19h")
    telephone = models.CharField("téléphone", max_length=30, blank=True)
    capacite = models.PositiveIntegerField(
        "capacité",
        validators=[MinValueValidator(1)],
        help_text="Nombre maximum de colis que le relais peut stocker.",
    )
    occupation = models.PositiveIntegerField(
        default=0,
        help_text="Nombre de colis actuellement stockés dans le relais.",
    )
    actif = models.BooleanField(default=True)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="points_relais",
        limit_choices_to={"role": "RELAY_MANAGER"},
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    objects = PointRelaisQuerySet.as_manager()

    class Meta:
        verbose_name = "point relais"
        verbose_name_plural = "points relais"
        ordering = ["quartier", "nom"]
        constraints = [
            # Double sécurité : même si on contourne le code Python,
            # la base de données refuse une capacité nulle ou une occupation trop grande.
            models.CheckConstraint(
                condition=models.Q(capacite__gt=0),
                name="pointrelais_capacite_strictement_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(occupation__lte=F("capacite")),
                name="pointrelais_occupation_inferieure_capacite",
            ),
        ]

    def __str__(self):
        return f"{self.nom} ({self.quartier})"

    @property
    def places_disponibles(self):
        return max(self.capacite - self.occupation, 0)

    @property
    def est_complet(self):
        return self.occupation >= self.capacite

    @property
    def est_disponible(self):
        return self.actif and not self.est_complet

    def clean(self):
        super().clean()
        if self.capacite is not None and self.capacite <= 0:
            raise ValidationError({"capacite": "La capacité doit être strictement positive."})
        if self.capacite is not None and self.occupation > self.capacite:
            raise ValidationError(
                {"capacite": "La capacité ne peut pas être inférieure à l'occupation actuelle."}
            )

    def verifier_disponibilite(self):
        """Lève une ValidationError si le relais ne peut pas recevoir de colis.

        Cette méthode est destinée aux autres modules (colis, dépôt) :
        on l'appelle avant d'affecter ou de déposer un colis.
        """
        if not self.actif:
            raise ValidationError("Ce point relais est inactif.")
        if self.est_complet:
            raise ValidationError("Ce point relais est complet.")
