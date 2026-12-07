from io import StringIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import UserRole

from .models import PointRelais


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
