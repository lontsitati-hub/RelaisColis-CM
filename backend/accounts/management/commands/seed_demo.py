import os

from django.core.management.base import BaseCommand

from accounts.models import User, UserRole
from depots.models import Depot, Retrait


DEMO_PASSWORD = os.environ.get("RELAISCOLIS_DEMO_PASSWORD", "Demo123!")

DEMO_USERS = (
    {
        "username": "admin_demo",
        "email": "admin.demo@relaiscolis.local",
        "first_name": "Admin",
        "last_name": "Demo",
        "role": UserRole.ADMIN,
        "is_staff": True,
        "is_superuser": True,
    },
    {
        "username": "gestionnaire_demo",
        "email": "gestionnaire.demo@relaiscolis.local",
        "first_name": "Gestionnaire",
        "last_name": "Demo",
        "role": UserRole.MANAGER,
    },
    {
        "username": "responsable_demo",
        "email": "responsable.demo@relaiscolis.local",
        "first_name": "Responsable",
        "last_name": "Demo",
        "role": UserRole.RELAY_MANAGER,
    },
    {
        "username": "client_demo",
        "email": "client.demo@relaiscolis.local",
        "first_name": "Client",
        "last_name": "Demo",
        "role": UserRole.CLIENT,
    },
    {
        "username": "livreur_demo",
        "email": "livreur.demo@relaiscolis.local",
        "first_name": "Livreur",
        "last_name": "Demo",
        "role": UserRole.COURIER,
    },
)

# Comptes de présentation : les identifiants correspondent aux membres de l'équipe.
# Les comptes *_demo ci-dessus restent disponibles pour la rétrocompatibilité.
ACTOR_USERS = (
    {
        "username": "rayan",
        "email": "rayan@relaiscolis.local",
        "first_name": "Rayan",
        "last_name": "Chef / Relais",
        "role": UserRole.ADMIN,
        "is_staff": True,
        "is_superuser": True,
    },
    {
        "username": "danielle",
        "email": "danielle@relaiscolis.local",
        "first_name": "Danielle",
        "last_name": "Gestionnaire",
        "role": UserRole.MANAGER,
    },
    {
        "username": "pool",
        "email": "pool@relaiscolis.local",
        "first_name": "Pool",
        "last_name": "Client",
        "role": UserRole.CLIENT,
    },
    {
        "username": "kelsey",
        "email": "kelsey@relaiscolis.local",
        "first_name": "Kelsey",
        "last_name": "Livreur",
        "role": UserRole.COURIER,
    },
)


class Command(BaseCommand):
    help = "Crée ou met à jour les comptes historiques et nominatifs de démonstration."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-password",
            action="store_true",
            help="Réinitialise le mot de passe des utilisateurs de démonstration.",
        )

    def handle(self, *args, **options):
        reset_password = options["reset_password"]
        created_count = 0
        updated_count = 0

        # Ryan et Rayan désignent la même personne : réattribuer les opérations
        # protégées avant de supprimer l'ancien identifiant distinct.
        ancien_ryan = User.objects.filter(username="ryan").first()
        rayan = User.objects.filter(username="rayan").first()
        if ancien_ryan and rayan:
            Depot.objects.filter(confirme_par=ancien_ryan).update(confirme_par=rayan)
            Retrait.objects.filter(confirme_par=ancien_ryan).update(confirme_par=rayan)
            ancien_ryan.delete()

        for user_data in (*DEMO_USERS, *ACTOR_USERS):
            username = user_data["username"]
            defaults = {key: value for key, value in user_data.items() if key != "username"}
            user, created = User.objects.get_or_create(username=username, defaults=defaults)

            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
                created_count += 1
                action = "créé"
            else:
                changed = False
                for field, value in defaults.items():
                    if getattr(user, field) != value:
                        setattr(user, field, value)
                        changed = True
                if reset_password:
                    user.set_password(DEMO_PASSWORD)
                    changed = True
                if changed:
                    user.save()
                    updated_count += 1
                action = "mis à jour" if changed else "déjà présent"

            self.stdout.write(f"{username}: {action}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Données de démonstration terminées : {created_count} créé(s), "
                f"{updated_count} mis à jour."
            )
        )
