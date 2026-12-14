from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from colis.models import Colis
from depots.services import deposer_colis, retirer_colis
from relais.models import PointRelais

from .models import HistoriqueStatut
from .services import enregistrer_changement


User = get_user_model()


class HistoriqueStatutTests(TestCase):
    def setUp(self):
        self.client = User.objects.create_user(
            username="client_suivi",
            password="Test123!",
            role="CLIENT",
        )
        self.operateur = User.objects.create_user(
            username="operateur_suivi",
            password="Test123!",
            role="RELAY_MANAGER",
        )
        self.relais = PointRelais.objects.create(
            nom="Relais Suivi",
            adresse="1 rue du Suivi",
            quartier="Akwa",
            ville="Douala",
            capacite=10,
            responsable=self.operateur,
        )
        self.colis = Colis.objects.create(client=self.client, relais=self.relais)

    def test_enregistre_une_transition_avec_operateur(self):
        historique = enregistrer_changement(
            self.colis,
            Colis.Statut.ENREGISTRE,
            Colis.Statut.DEPOSE,
            self.operateur,
        )

        self.assertEqual(HistoriqueStatut.objects.count(), 1)
        self.assertEqual(historique.colis, self.colis)
        self.assertEqual(historique.ancien_statut, Colis.Statut.ENREGISTRE)
        self.assertEqual(historique.nouveau_statut, Colis.Statut.DEPOSE)
        self.assertEqual(historique.operateur, self.operateur)

    def test_refuse_une_transition_sans_changement(self):
        with self.assertRaises(ValidationError):
            enregistrer_changement(
                self.colis,
                Colis.Statut.ENREGISTRE,
                Colis.Statut.ENREGISTRE,
                self.operateur,
            )

        self.assertEqual(HistoriqueStatut.objects.count(), 0)

    def test_refuse_un_nouveau_statut_vide(self):
        with self.assertRaises(ValidationError):
            enregistrer_changement(
                self.colis,
                Colis.Statut.ENREGISTRE,
                "",
                self.operateur,
            )

        self.assertEqual(HistoriqueStatut.objects.count(), 0)

    def test_ne_cree_pas_d_historique_si_la_transition_est_invalide(self):
        with self.assertRaises(ValidationError):
            enregistrer_changement(
                self.colis,
                Colis.Statut.DEPOSE,
                Colis.Statut.DEPOSE,
                self.operateur,
            )

        self.assertFalse(
            HistoriqueStatut.objects.filter(colis=self.colis).exists()
        )

    def test_depot_et_retrait_creent_leur_historique(self):
        deposer_colis(self.colis, self.operateur)
        self.assertEqual(
            list(
                HistoriqueStatut.objects.values_list(
                    "ancien_statut", "nouveau_statut", "operateur_id"
                )
            ),
            [(Colis.Statut.ENREGISTRE, Colis.Statut.DEPOSE, self.operateur.pk)],
        )

        retirer_colis(self.colis, self.colis.code_retrait, self.operateur)
        self.assertEqual(
            list(
                HistoriqueStatut.objects.values_list(
                    "ancien_statut", "nouveau_statut", "operateur_id"
                )
            ),
            [
                (Colis.Statut.ENREGISTRE, Colis.Statut.DEPOSE, self.operateur.pk),
                (Colis.Statut.DEPOSE, Colis.Statut.RETIRE, self.operateur.pk),
            ],
        )
