"""Jeu de données de démonstration pour le dépôt et le retrait.

Crée des colis dans les trois états du cycle de vie (enregistré, déposé,
retiré), répartis sur les relais existants, plus un petit relais dédié
rempli à 100 % pour pouvoir démontrer en direct le refus d'un nouveau dépôt.

Cette commande est rejouable : elle supprime d'abord ses propres données
(colis du client de démonstration, dépôts, retraits, et le relais de
démonstration qu'elle crée) avant de les régénérer, pour ne jamais créer de
doublons.

Elle ne simule pas de colis expiré ou retourné : les statuts `EXPIRE` et
`RETOURNE` n'existent pas encore dans `Colis.Statut` (ils appartiennent au
module `suivi`). Les inventer ici créerait une donnée qui ne correspondrait à
aucun statut réel tant que ce module n'est pas fusionné.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from accounts.models import User, UserRole
from colis.models import Colis
from relais.models import PointRelais

from depots.models import Depot, Retrait
from depots.services import deposer_colis, retirer_colis
from suivi.models import HistoriqueStatut

NOM_RELAIS_COMPLET = "Relais Demo Complet"
NOMS_RELAIS_EXISTANTS = ("Relais Akwa Centre", "Relais Bonapriso", "Relais Bonamoussadi")


class Command(BaseCommand):
    help = (
        "Crée un jeu de colis de démonstration (enregistrés, déposés, retirés) "
        "et un relais rempli à 100 % pour démontrer le refus de dépôt."
    )

    def handle(self, *args, **options):
        utilisateurs = self._charger_utilisateurs()
        if utilisateurs is None:
            return
        client, responsable, admin = utilisateurs

        relais = self._charger_relais()
        if relais is None:
            return
        akwa_centre, bonapriso, bonamoussadi = relais

        with transaction.atomic():
            self._nettoyer(client)
            relais_complet = self._creer_relais_complet(responsable)

            # Colis enregistrés : pas encore déposés, le code n'est pas actif.
            for relais_cible in (akwa_centre, akwa_centre, bonapriso, bonapriso,
                                  bonamoussadi, bonamoussadi):
                Colis.objects.create(client=client, relais=relais_cible)

            # Colis déposés : code actif, prêts pour une démonstration de retrait.
            self._deposer(client, akwa_centre, responsable)
            self._deposer(client, akwa_centre, responsable)
            self._deposer(client, bonapriso, admin)
            # Celui-ci remplit l'unique place du relais de démonstration.
            self._deposer(client, relais_complet, responsable)

            # Colis retirés : pour montrer un code déjà invalidé.
            for _ in range(2):
                colis = self._deposer(client, akwa_centre, responsable)
                retirer_colis(colis, colis.code_retrait, responsable)

        total = Colis.objects.filter(client=client).count()
        actifs = Colis.objects.filter(client=client, code_actif=True).count()
        relais_complet.refresh_from_db()

        self.stdout.write(self.style.SUCCESS(f"{total} colis de démonstration créés."))
        self.stdout.write(f"{actifs} colis déposés avec un code encore utilisable.")
        self.stdout.write(
            f"Relais rempli pour la démonstration : {relais_complet.nom} "
            f"({relais_complet.occupation}/{relais_complet.capacite})."
        )
        self.stdout.write(
            self.style.WARNING(
                "Pas de colis expiré ni retourné : en attente des statuts "
                "EXPIRE/RETOURNE du module de suivi."
            )
        )

    def _charger_utilisateurs(self):
        try:
            client = User.objects.filter(
                username="pool", role=UserRole.CLIENT
            ).first() or User.objects.get(username="client_demo", role=UserRole.CLIENT)
            responsable = User.objects.filter(
                username="ryan", role=UserRole.RELAY_MANAGER
            ).first() or User.objects.get(
                username="responsable_demo", role=UserRole.RELAY_MANAGER
            )
            admin = User.objects.filter(
                username="rayan", role=UserRole.ADMIN
            ).first() or User.objects.get(username="admin_demo", role=UserRole.ADMIN)
        except User.DoesNotExist:
            self.stdout.write(
                self.style.WARNING(
                    "Utilisateurs de démonstration introuvables : lancez d'abord "
                    "`python manage.py seed_demo`."
                )
            )
            return None
        return client, responsable, admin

    def _charger_relais(self):
        trouves = {nom: PointRelais.objects.filter(nom=nom).first() for nom in NOMS_RELAIS_EXISTANTS}
        manquants = [nom for nom, relais in trouves.items() if relais is None]
        if manquants:
            self.stdout.write(
                self.style.WARNING(
                    "Relais introuvables (" + ", ".join(manquants) + ") : lancez d'abord "
                    "`python manage.py seed_relais`."
                )
            )
            return None
        return tuple(trouves[nom] for nom in NOMS_RELAIS_EXISTANTS)

    def _nettoyer(self, client):
        """Supprime les données des anciens et nouveaux comptes de démonstration."""
        clients_demo = User.objects.filter(
            username__in=("pool", "client_demo"), role=UserRole.CLIENT
        )
        colis_demo = Colis.objects.filter(
            Q(client__in=clients_demo) | Q(relais__nom=NOM_RELAIS_COMPLET)
        )
        Retrait.objects.filter(colis__in=colis_demo).delete()
        Depot.objects.filter(colis__in=colis_demo).delete()
        HistoriqueStatut.objects.filter(colis__in=colis_demo).delete()
        colis_demo.delete()
        PointRelais.objects.filter(nom=NOM_RELAIS_COMPLET).delete()

    def _creer_relais_complet(self, responsable):
        return PointRelais.objects.create(
            nom=NOM_RELAIS_COMPLET,
            adresse="Rue de démonstration",
            quartier="Bali",
            horaires="Lun-Sam 8h-18h",
            capacite=1,
            responsable=responsable,
        )

    def _deposer(self, client, relais_cible, operateur):
        colis = Colis.objects.create(client=client, relais=relais_cible)
        deposer_colis(colis, operateur)
        colis.refresh_from_db()
        return colis
