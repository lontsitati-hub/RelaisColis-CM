"""Tests du module dépôt / retrait.

Deux groupes de tests :

1. Les briques de sécurité (`NormalisationCodeTests`, `ComparaisonCodeTests`,
   `HabilitationOperateurTests`), qui ne dépendent que des permissions et de
   la comparaison de code, pas du modèle `Colis`.
2. Le parcours complet via l'API (`WorkflowDepotRetraitTests`), qui couvre les
   six tests exigés pour ce livrable : dépôt accepté si place disponible,
   dépôt refusé si relais complet, code incorrect refusé, code réutilisé
   refusé, opérateur non autorisé refusé et occupation diminuée après
   retrait.
"""

from django.test import TestCase
from rest_framework.test import APITestCase

from accounts.models import User, UserRole
from colis.models import Colis
from relais.models import PointRelais

from .permissions import est_responsable_du_relais
from .securite import codes_correspondent, normaliser_code


class NormalisationCodeTests(TestCase):
    """Le code est recopié à la main : la saisie doit être tolérante."""

    def test_espaces_tirets_et_casse_sont_ignores(self):
        self.assertEqual(normaliser_code("  a4b-9c 2d "), "A4B9C2D")

    def test_valeur_absente_devient_chaine_vide(self):
        self.assertEqual(normaliser_code(None), "")
        self.assertEqual(normaliser_code(1234), "")


class ComparaisonCodeTests(TestCase):
    """Un code juste passe, tout le reste est refusé."""

    def test_code_correct_accepte_malgre_la_mise_en_forme(self):
        self.assertTrue(codes_correspondent("a4b-9c2d", "A4B9C2D"))

    def test_code_incorrect_refuse(self):
        self.assertFalse(codes_correspondent("A4B9C2E", "A4B9C2D"))

    def test_code_partiel_refuse(self):
        self.assertFalse(codes_correspondent("A4B9", "A4B9C2D"))

    def test_code_vide_refuse_meme_si_le_code_attendu_est_vide(self):
        # Sans cette garde, un colis sans code généré serait retirable sans code.
        self.assertFalse(codes_correspondent("", ""))
        self.assertFalse(codes_correspondent(None, "A4B9C2D"))
        self.assertFalse(codes_correspondent("A4B9C2D", None))


class HabilitationOperateurTests(TestCase):
    """Seul le responsable du relais concerné confirme un dépôt ou un retrait."""

    @classmethod
    def setUpTestData(cls):
        cls.responsable_akwa = User.objects.create(
            username="responsable_akwa", role=UserRole.RELAY_MANAGER
        )
        cls.responsable_bonapriso = User.objects.create(
            username="responsable_bonapriso", role=UserRole.RELAY_MANAGER
        )
        cls.admin = User.objects.create(username="admin_test", role=UserRole.ADMIN)
        cls.client_user = User.objects.create(username="client_test", role=UserRole.CLIENT)
        cls.livreur = User.objects.create(username="livreur_test", role=UserRole.COURIER)
        cls.gestionnaire = User.objects.create(
            username="gestionnaire_test", role=UserRole.MANAGER
        )

        cls.relais_akwa = PointRelais.objects.create(
            nom="Relais Akwa Test",
            adresse="Boulevard de la Liberté",
            quartier="Akwa",
            horaires="Lun-Sam 8h-19h",
            capacite=5,
            responsable=cls.responsable_akwa,
        )
        cls.relais_sans_responsable = PointRelais.objects.create(
            nom="Relais Bonamoussadi Test",
            adresse="Carrefour Kotto",
            quartier="Bonamoussadi",
            horaires="Lun-Dim 7h-21h",
            capacite=5,
        )

    def test_responsable_du_relais_autorise(self):
        self.assertTrue(est_responsable_du_relais(self.responsable_akwa, self.relais_akwa))

    def test_responsable_d_un_autre_relais_refuse(self):
        self.assertFalse(
            est_responsable_du_relais(self.responsable_bonapriso, self.relais_akwa)
        )

    def test_roles_sans_rapport_refuses(self):
        for utilisateur in (self.client_user, self.livreur, self.gestionnaire):
            with self.subTest(role=utilisateur.role):
                self.assertFalse(est_responsable_du_relais(utilisateur, self.relais_akwa))

    def test_administrateur_autorise_pour_reprise_d_incident(self):
        self.assertTrue(est_responsable_du_relais(self.admin, self.relais_akwa))

    def test_relais_sans_responsable_refuse_un_responsable_de_relais(self):
        self.assertFalse(
            est_responsable_du_relais(self.responsable_akwa, self.relais_sans_responsable)
        )

    def test_relais_absent_refuse(self):
        self.assertFalse(est_responsable_du_relais(self.responsable_akwa, None))


class WorkflowDepotRetraitTests(APITestCase):
    """Les six tests exigés pour le livrable « dépôt, retrait et sécurité »."""

    def setUp(self):
        self.responsable = User.objects.create_user(
            username="responsable_depot", password="x", role=UserRole.RELAY_MANAGER
        )
        self.autre_responsable = User.objects.create_user(
            username="responsable_ailleurs", password="x", role=UserRole.RELAY_MANAGER
        )
        self.client_demo = User.objects.create_user(
            username="client_depot", password="x", role=UserRole.CLIENT
        )
        self.relais = PointRelais.objects.create(
            nom="Relais Test Dépôt",
            adresse="Rue du Test",
            quartier="Akwa",
            horaires="Lun-Sam 8h-19h",
            capacite=1,
            responsable=self.responsable,
        )
        self.colis = Colis.objects.create(client=self.client_demo, relais=self.relais)

    def _deposer(self, colis):
        return self.client.post(f"/api/colis/{colis.id}/deposer/")

    def _retirer(self, colis, code):
        return self.client.post(f"/api/colis/{colis.id}/retirer/", {"code": code})

    def test_depot_accepte_si_place_disponible(self):
        self.client.force_authenticate(self.responsable)

        reponse = self._deposer(self.colis)

        self.assertEqual(reponse.status_code, 201)
        self.colis.refresh_from_db()
        self.relais.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.DEPOSE)
        self.assertTrue(self.colis.code_actif)
        self.assertEqual(self.relais.occupation, 1)

    def test_depot_refuse_si_relais_complet(self):
        # L'unique place du relais est occupée par un premier colis.
        premier_colis = Colis.objects.create(client=self.client_demo, relais=self.relais)
        self.client.force_authenticate(self.responsable)
        self.assertEqual(self._deposer(premier_colis).status_code, 201)

        reponse = self._deposer(self.colis)

        self.assertEqual(reponse.status_code, 400)
        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.ENREGISTRE)

    def test_code_incorrect_refuse(self):
        self.client.force_authenticate(self.responsable)
        self._deposer(self.colis)

        reponse = self._retirer(self.colis, "000000")

        self.assertEqual(reponse.status_code, 400)
        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.DEPOSE)

    def test_code_reutilise_refuse(self):
        self.client.force_authenticate(self.responsable)
        self._deposer(self.colis)
        code = self.colis.code_retrait

        premiere_tentative = self._retirer(self.colis, code)
        deuxieme_tentative = self._retirer(self.colis, code)

        self.assertEqual(premiere_tentative.status_code, 200)
        self.assertEqual(deuxieme_tentative.status_code, 400)

    def test_operateur_non_autorise_refuse(self):
        self.client.force_authenticate(self.autre_responsable)

        reponse = self._deposer(self.colis)

        self.assertEqual(reponse.status_code, 403)
        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.ENREGISTRE)

    def test_occupation_diminuee_apres_retrait(self):
        self.client.force_authenticate(self.responsable)
        self._deposer(self.colis)
        self.relais.refresh_from_db()
        self.assertEqual(self.relais.occupation, 1)

        reponse = self._retirer(self.colis, self.colis.code_retrait)

        self.assertEqual(reponse.status_code, 200)
        self.relais.refresh_from_db()
        self.assertEqual(self.relais.occupation, 0)
