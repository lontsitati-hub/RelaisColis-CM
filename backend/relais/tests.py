from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import UserRole

from .models import PointRelais
from .services import liberer_une_place, occuper_une_place


User = get_user_model()


def creer_relais(**kwargs):
    valeurs = {
        "nom": "Relais test",
        "adresse": "Rue test",
        "quartier": "Akwa",
        "horaires": "Lun-Sam 8h-19h",
        "capacite": 10,
    }
    valeurs.update(kwargs)
    return PointRelais.objects.create(**valeurs)


class RechercheRelaisTests(TestCase):
    """Les 4 tests présentés à la soutenance."""

    def setUp(self):
        self.client = APIClient()
        self.client_demo = User.objects.create_user(
            username="client", password="MotDePasse123!", role=UserRole.CLIENT
        )
        self.client.force_authenticate(self.client_demo)

    def test_recherche_par_quartier(self):
        creer_relais(nom="Relais Akwa", quartier="Akwa")
        creer_relais(nom="Relais Bonapriso", quartier="Bonapriso")

        response = self.client.get("/api/relais/", {"quartier": "akwa"})

        self.assertEqual(response.status_code, 200)
        noms = [relais["nom"] for relais in response.data["data"]]
        self.assertEqual(noms, ["Relais Akwa"])

    def test_relais_inactif_exclu(self):
        creer_relais(nom="Relais Akwa ouvert", actif=True)
        creer_relais(nom="Relais Akwa fermé", actif=False)

        response = self.client.get("/api/relais/", {"quartier": "Akwa"})

        noms = [relais["nom"] for relais in response.data["data"]]
        self.assertEqual(noms, ["Relais Akwa ouvert"])
        self.assertNotIn("Relais Akwa fermé", PointRelais.objects.disponibles().values_list("nom", flat=True))

    def test_relais_complet_refuse(self):
        complet = creer_relais(nom="Relais complet", capacite=2, occupation=2)
        creer_relais(nom="Relais avec place", capacite=2, occupation=1)

        response = self.client.get("/api/relais/", {"quartier": "Akwa", "disponible": "true"})

        noms = [relais["nom"] for relais in response.data["data"]]
        self.assertEqual(noms, ["Relais avec place"])
        with self.assertRaisesMessage(ValidationError, "complet"):
            complet.verifier_disponibilite()

    def test_capacite_strictement_positive(self):
        relais = PointRelais(nom="Relais vide", adresse="Rue", quartier="Akwa", horaires="8h-19h", capacite=0)
        with self.assertRaises(ValidationError):
            relais.full_clean()

        # La base de données refuse aussi une capacité nulle.
        with self.assertRaises(IntegrityError):
            creer_relais(nom="Relais zéro", capacite=0)


class GestionRelaisApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.gestionnaire = User.objects.create_user(
            username="gestionnaire", password="MotDePasse123!", role=UserRole.MANAGER
        )
        self.client_demo = User.objects.create_user(
            username="client", password="MotDePasse123!", role=UserRole.CLIENT
        )
        self.donnees = {
            "nom": "Relais Deido",
            "adresse": "Rue de Deido",
            "quartier": "Deido",
            "repere": "Face au stade",
            "horaires": "Lun-Sam 8h-18h",
            "capacite": 12,
        }

    def test_utilisateur_non_connecte_refuse(self):
        response = self.client.get("/api/relais/")
        self.assertEqual(response.status_code, 401)

    def test_gestionnaire_cree_et_modifie_un_relais(self):
        self.client.force_authenticate(self.gestionnaire)

        response = self.client.post("/api/relais/", self.donnees, format="json")
        self.assertEqual(response.status_code, 201)
        relais_id = response.data["data"]["id"]
        self.assertEqual(response.data["data"]["places_disponibles"], 12)

        response = self.client.patch(f"/api/relais/{relais_id}/", {"horaires": "Lun-Dim 7h-21h"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["horaires"], "Lun-Dim 7h-21h")

        response = self.client.get(f"/api/relais/{relais_id}/")
        self.assertEqual(response.data["data"]["nom"], "Relais Deido")

    def test_client_ne_peut_pas_creer_de_relais(self):
        self.client.force_authenticate(self.client_demo)
        response = self.client.post("/api/relais/", self.donnees, format="json")
        self.assertEqual(response.status_code, 403)

    def test_api_refuse_une_capacite_nulle(self):
        self.client.force_authenticate(self.gestionnaire)
        response = self.client.post("/api/relais/", {**self.donnees, "capacite": 0}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("capacite", response.data)

    def test_gestionnaire_voit_les_relais_inactifs_sur_demande(self):
        creer_relais(nom="Relais fermé", actif=False)
        self.client.force_authenticate(self.gestionnaire)

        self.assertEqual(len(self.client.get("/api/relais/").data["data"]), 0)
        response = self.client.get("/api/relais/", {"inclure_inactifs": "true"})
        self.assertEqual(len(response.data["data"]), 1)


class DonneesDemoTests(TestCase):
    def test_seed_relais_cree_quatre_relais_sans_doublon(self):
        call_command("seed_demo", stdout=StringIO())
        call_command("seed_relais", stdout=StringIO())
        call_command("seed_relais", stdout=StringIO())

        self.assertEqual(PointRelais.objects.count(), 4)
        akwa = PointRelais.objects.disponibles().par_quartier("Akwa")
        self.assertEqual([r.nom for r in akwa], ["Relais Akwa Centre"])
        self.assertEqual(akwa[0].responsable.username, "responsable_demo")


class PermissionsRelaisTests(TestCase):
    """Qui a le droit de faire quoi sur /api/relais/ ?"""

    def setUp(self):
        self.client = APIClient()
        self.utilisateurs = {
            role: User.objects.create_user(
                username=f"user-{role.lower()}", password="MotDePasse123!", role=role
            )
            for role in UserRole.values
        }
        self.relais = creer_relais(nom="Relais Akwa Centre")
        self.relais_inactif = creer_relais(nom="Relais Akwa Nord", actif=False)
        self.donnees = {
            "nom": "Relais Deido",
            "adresse": "Rue de Deido",
            "quartier": "Deido",
            "horaires": "Lun-Sam 8h-18h",
            "capacite": 12,
        }

    def connecter(self, role):
        self.client.force_authenticate(self.utilisateurs[role])

    def test_utilisateur_non_connecte_refuse_sur_le_detail(self):
        response = self.client.get(f"/api/relais/{self.relais.id}/")
        self.assertEqual(response.status_code, 401)

    def test_tous_les_roles_peuvent_consulter(self):
        for role in UserRole.values:
            with self.subTest(role=role):
                self.connecter(role)
                self.assertEqual(self.client.get("/api/relais/").status_code, 200)
                self.assertEqual(self.client.get(f"/api/relais/{self.relais.id}/").status_code, 200)

    def test_seuls_admin_et_gestionnaire_peuvent_creer(self):
        attendus = {
            UserRole.ADMIN: 201,
            UserRole.MANAGER: 201,
            UserRole.RELAY_MANAGER: 403,
            UserRole.CLIENT: 403,
            UserRole.COURIER: 403,
        }
        for numero, (role, code) in enumerate(attendus.items()):
            with self.subTest(role=role):
                self.connecter(role)
                donnees = {**self.donnees, "nom": f"Relais {numero}"}
                response = self.client.post("/api/relais/", donnees, format="json")
                self.assertEqual(response.status_code, code)

    def test_seuls_admin_et_gestionnaire_peuvent_modifier(self):
        attendus = {
            UserRole.ADMIN: 200,
            UserRole.MANAGER: 200,
            UserRole.RELAY_MANAGER: 403,
            UserRole.CLIENT: 403,
            UserRole.COURIER: 403,
        }
        url = f"/api/relais/{self.relais.id}/"
        for role, code in attendus.items():
            with self.subTest(role=role):
                self.connecter(role)
                patch = self.client.patch(url, {"horaires": "Lun-Dim 7h-21h"}, format="json")
                put = self.client.put(url, {**self.donnees, "nom": "Relais Akwa Centre"}, format="json")
                self.assertEqual(patch.status_code, code)
                self.assertEqual(put.status_code, code)

    def test_suppression_interdite_a_tous(self):
        # On désactive un relais (actif=false) au lieu de le supprimer,
        # pour ne pas perdre l'historique des colis qui y sont passés.
        self.connecter(UserRole.ADMIN)
        response = self.client.delete(f"/api/relais/{self.relais.id}/")
        self.assertEqual(response.status_code, 405)
        self.assertTrue(PointRelais.objects.filter(id=self.relais.id).exists())

    def test_occupation_non_modifiable_par_l_api(self):
        self.connecter(UserRole.MANAGER)
        self.client.patch(f"/api/relais/{self.relais.id}/", {"occupation": 5}, format="json")
        self.relais.refresh_from_db()
        self.assertEqual(self.relais.occupation, 0)

    def test_client_ne_voit_pas_un_relais_inactif(self):
        self.connecter(UserRole.CLIENT)

        liste = self.client.get("/api/relais/", {"inclure_inactifs": "true"})
        detail = self.client.get(f"/api/relais/{self.relais_inactif.id}/")

        noms = [relais["nom"] for relais in liste.data["data"]]
        self.assertNotIn("Relais Akwa Nord", noms)
        self.assertEqual(detail.status_code, 404)

    def test_gestionnaire_peut_reactiver_un_relais_inactif(self):
        self.connecter(UserRole.MANAGER)
        url = f"/api/relais/{self.relais_inactif.id}/"
        response = self.client.patch(url, {"actif": True}, format="json")
        self.assertEqual(response.status_code, 200)
        self.relais_inactif.refresh_from_db()
        self.assertTrue(self.relais_inactif.actif)


class OccupationRelaisTests(TestCase):
    """Mise à jour de l'occupation dans une transaction (utilisée par les dépôts et retraits)."""

    def test_occuper_une_place_augmente_l_occupation(self):
        relais = creer_relais(capacite=2)

        relais = occuper_une_place(relais)

        self.assertEqual(relais.occupation, 1)
        self.assertEqual(relais.places_disponibles, 1)

    def test_derniere_place_ne_peut_pas_etre_prise_deux_fois(self):
        relais = creer_relais(capacite=1)
        # Deux opérateurs ont chargé le relais au même moment : tous deux voient 1 place libre.
        vue_operateur_1 = PointRelais.objects.get(pk=relais.pk)
        vue_operateur_2 = PointRelais.objects.get(pk=relais.pk)

        occuper_une_place(vue_operateur_1)
        with self.assertRaisesMessage(ValidationError, "complet"):
            occuper_une_place(vue_operateur_2)

        relais.refresh_from_db()
        self.assertEqual(relais.occupation, 1)

    def test_relais_inactif_refuse_un_depot(self):
        relais = creer_relais(actif=False)

        with self.assertRaisesMessage(ValidationError, "inactif"):
            occuper_une_place(relais)

        relais.refresh_from_db()
        self.assertEqual(relais.occupation, 0)

    def test_liberer_une_place_diminue_l_occupation(self):
        relais = creer_relais(capacite=2, occupation=2)

        relais = liberer_une_place(relais.pk)

        self.assertEqual(relais.occupation, 1)
        self.assertTrue(relais.est_disponible)

    def test_occupation_ne_devient_jamais_negative(self):
        relais = creer_relais(occupation=0)

        with self.assertRaises(ValidationError):
            liberer_une_place(relais)

        relais.refresh_from_db()
        self.assertEqual(relais.occupation, 0)
