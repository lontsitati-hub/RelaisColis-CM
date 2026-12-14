"""Gestion de l'occupation des points relais.

Ces deux fonctions sont le seul endroit où l'occupation d'un relais change.
Le dépôt (Kelsey) appelle `occuper_une_place` et le retrait appelle
`liberer_une_place`, à l'intérieur de leur propre transaction.

Pourquoi c'est sûr même si deux livreurs déposent en même temps :
1. `transaction.atomic` : tout réussit ou tout est annulé.
2. `select_for_update` : sur PostgreSQL, la ligne du relais est verrouillée
   jusqu'à la fin de la transaction ; le second dépôt attend le premier.
3. La mise à jour est conditionnelle et faite par la base elle-même
   (`occupation < capacite` puis `occupation + 1` en une seule requête SQL).
   Même sans verrou (SQLite), deux dépôts ne peuvent pas prendre la même
   dernière place.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F

from .models import PointRelais


def _identifiant(relais):
    return relais.pk if isinstance(relais, PointRelais) else relais


@transaction.atomic
def occuper_une_place(relais):
    """Ajoute un colis au relais. Refuse si le relais est inactif ou complet."""
    relais_id = _identifiant(relais)
    relais = PointRelais.objects.select_for_update().get(pk=relais_id)
    relais.verifier_disponibilite()

    lignes_modifiees = PointRelais.objects.filter(
        pk=relais_id,
        actif=True,
        occupation__lt=F("capacite"),
    ).update(occupation=F("occupation") + 1)

    if lignes_modifiees == 0:
        raise ValidationError("Ce point relais est complet.")

    relais.refresh_from_db()
    return relais


@transaction.atomic
def liberer_une_place(relais):
    """Retire un colis du relais (retrait ou retour). L'occupation ne passe jamais sous 0."""
    relais_id = _identifiant(relais)
    relais = PointRelais.objects.select_for_update().get(pk=relais_id)

    lignes_modifiees = PointRelais.objects.filter(
        pk=relais_id,
        occupation__gt=0,
    ).update(occupation=F("occupation") - 1)

    if lignes_modifiees == 0:
        raise ValidationError("Ce point relais ne contient aucun colis.")

    relais.refresh_from_db()
    return relais
