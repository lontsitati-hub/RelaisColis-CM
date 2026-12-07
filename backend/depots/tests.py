"""Tests des briques de sécurité du dépôt et du retrait.

Ces tests portent sur les deux règles du module qui ne dépendent pas encore du
modèle `Colis` : l'habilitation de l'opérateur et la comparaison du code de
retrait. Les tests d'API (`deposer/`, `retirer/`) seront ajoutés avec les
modèles, conformément à `docs/contrat-depot-retrait.md`.
"""

from django.test import TestCase

from accounts.models import User, UserRole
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
