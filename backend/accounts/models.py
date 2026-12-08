from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    ADMIN = "ADMIN", "Administrateur"
    MANAGER = "MANAGER", "Gestionnaire"
    RELAY_MANAGER = "RELAY_MANAGER", "Responsable de relais"
    CLIENT = "CLIENT", "Client"
    COURIER = "COURIER", "Livreur"


class User(AbstractUser):
    """Utilisateur métier de RelaisColis CM avec un rôle explicite."""

    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CLIENT,
    )

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
