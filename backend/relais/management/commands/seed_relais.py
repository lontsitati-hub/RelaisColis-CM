from django.core.management.base import BaseCommand

from accounts.models import User, UserRole
from relais.models import PointRelais


# Les quatre relais du scénario de démonstration (Douala).
# Deux relais sont à Akwa : un actif et un inactif, pour montrer
# que la recherche "Akwa" ne propose que le relais ouvert.
DEMO_RELAIS = (
    {
        "nom": "Relais Akwa Centre",
        "adresse": "Boulevard de la Liberté",
        "quartier": "Akwa",
        "repere": "En face de la pharmacie du Centre",
        "horaires": "Lun-Sam 8h-19h",
        "telephone": "+237 690 00 00 01",
        "capacite": 20,
        "actif": True,
        "avec_responsable": True,
    },
    {
        "nom": "Relais Akwa Nord",
        "adresse": "Rue Joss",
        "quartier": "Akwa",
        "repere": "À côté de la station-service",
        "horaires": "Lun-Ven 9h-17h",
        "telephone": "+237 690 00 00 02",
        "capacite": 10,
        "actif": False,
        "avec_responsable": False,
    },
    {
        "nom": "Relais Bonapriso",
        "adresse": "Rue Njo-Njo",
        "quartier": "Bonapriso",
        "repere": "Derrière le supermarché",
        "horaires": "Lun-Sam 8h-20h",
        "telephone": "+237 690 00 00 03",
        "capacite": 15,
        "actif": True,
        "avec_responsable": False,
    },
    {
        "nom": "Relais Bonamoussadi",
        "adresse": "Carrefour Kotto",
        "quartier": "Bonamoussadi",
        "repere": "Près de l'entrée du marché",
        "horaires": "Lun-Dim 7h-21h",
        "telephone": "+237 690 00 00 04",
        "capacite": 25,
        "actif": True,
        "avec_responsable": False,
    },
)


class Command(BaseCommand):
    help = "Crée ou met à jour les quatre points relais de démonstration."

    def handle(self, *args, **options):
        # Le compte nominatif Ryan est privilégié ; l'ancien compte reste compatible.
        responsable = User.objects.filter(
            username="ryan", role=UserRole.RELAY_MANAGER
        ).first() or User.objects.filter(
            username="responsable_demo", role=UserRole.RELAY_MANAGER
        ).first()

        for data in DEMO_RELAIS:
            data = dict(data)
            avec_responsable = data.pop("avec_responsable")
            data["responsable"] = responsable if avec_responsable else None
            nom = data.pop("nom")

            # update_or_create : la commande peut être relancée sans créer de doublons.
            # L'occupation n'est pas modifiée, elle dépend des dépôts réels.
            relais, created = PointRelais.objects.update_or_create(nom=nom, defaults=data)
            etat = "créé" if created else "mis à jour"
            self.stdout.write(f"{relais.nom}: {etat}")

        if responsable is None:
            self.stdout.write(
                self.style.WARNING(
                    "Compte responsable introuvable : lancez d'abord `python manage.py seed_demo`."
                )
            )
        self.stdout.write(self.style.SUCCESS("Points relais de démonstration prêts."))
