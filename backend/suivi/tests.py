from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from colis.models import Colis
from depots.services import deposer_colis, retirer_colis
from relais.models import PointRelais

from .models import HistoriqueStatut
from .services import enregistrer_changement, expirer_colis, retourner_colis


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
        self.autre_client = User.objects.create_user(
            username="autre_client_suivi",
            password="Test123!",
            role="CLIENT",
        )
        self.gestionnaire = User.objects.create_user(
            username="gestionnaire_suivi",
            password="Test123!",
            role="MANAGER",
        )
        self.api_client = APIClient()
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

    def test_un_colis_expire_ne_peut_pas_etre_retire(self):
        deposer_colis(self.colis, self.operateur)
        self.colis.date_limite_retrait = timezone.now()
        self.colis.save(update_fields=["date_limite_retrait"])
        self.colis.refresh_from_db()

        with self.assertRaisesMessage(
            ValidationError, "Ce colis est expiré et ne peut plus être retiré."
        ):
            retirer_colis(self.colis, self.colis.code_retrait, self.operateur)

        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.DEPOSE)

    def test_expiration_puis_retour_liberent_le_relais_et_sont_historises(self):
        deposer_colis(self.colis, self.operateur)
        self.colis.date_limite_retrait = timezone.now()
        self.colis.save(update_fields=["date_limite_retrait"])
        self.colis.refresh_from_db()

        expirer_colis(self.colis, self.operateur)
        retourner_colis(self.colis, self.operateur)

        self.colis.refresh_from_db()
        self.relais.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.RETOURNE)
        self.assertEqual(self.relais.occupation, 0)
        self.assertEqual(
            list(
                HistoriqueStatut.objects.values_list(
                    "ancien_statut", "nouveau_statut"
                )
            ),
            [
                (Colis.Statut.ENREGISTRE, Colis.Statut.DEPOSE),
                (Colis.Statut.DEPOSE, Colis.Statut.EXPIRE),
                (Colis.Statut.EXPIRE, Colis.Statut.RETOURNE),
            ],
        )

    def test_client_proprietaire_peut_consulter_le_suivi(self):
        deposer_colis(self.colis, self.operateur)
        self.api_client.force_authenticate(self.client)

        response = self.api_client.get(f"/api/colis/{self.colis.pk}/suivi/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["reference"], self.colis.reference)
        self.assertEqual(len(response.data["data"]["historique"]), 1)

    def test_client_ne_peut_pas_consulter_le_suivi_d_un_autre_client(self):
        self.api_client.force_authenticate(self.autre_client)

        response = self.api_client.get(f"/api/colis/{self.colis.pk}/suivi/")

        self.assertEqual(response.status_code, 403)

    def test_traiter_expires_marque_expire_les_colis_deposes_en_retard(self):
        deposer_colis(self.colis, self.operateur)
        self.colis.date_limite_retrait = timezone.now() - timedelta(days=1)
        self.colis.save(update_fields=["date_limite_retrait"])
        self.api_client.force_authenticate(self.gestionnaire)

        response = self.api_client.post("/api/traiter-expires/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["traites"], 1)
        self.assertEqual(response.data["data"]["colis"], [self.colis.id])
        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.EXPIRE)

    def test_traiter_expires_ignore_les_colis_pas_encore_en_retard(self):
        deposer_colis(self.colis, self.operateur)
        self.api_client.force_authenticate(self.gestionnaire)

        response = self.api_client.post("/api/traiter-expires/")

        self.assertEqual(response.data["data"]["traites"], 0)
        self.colis.refresh_from_db()
        self.assertEqual(self.colis.statut, Colis.Statut.DEPOSE)

    def test_traiter_expires_refuse_aux_roles_sans_droit(self):
        self.api_client.force_authenticate(self.client)
        response = self.api_client.post("/api/traiter-expires/")
        self.assertEqual(response.status_code, 403)

    def test_retourner_colis_libere_le_relais(self):
        deposer_colis(self.colis, self.operateur)
        self.colis.date_limite_retrait = timezone.now()
        self.colis.save(update_fields=["date_limite_retrait"])
        expirer_colis(self.colis, self.operateur)
        self.api_client.force_authenticate(self.gestionnaire)

        response = self.api_client.post(f"/api/colis/{self.colis.pk}/retourner/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["statut"], Colis.Statut.RETOURNE)
        self.relais.refresh_from_db()
        self.assertEqual(self.relais.occupation, 0)

    def test_retourner_colis_refuse_si_pas_expire(self):
        deposer_colis(self.colis, self.operateur)
        self.api_client.force_authenticate(self.gestionnaire)

        response = self.api_client.post(f"/api/colis/{self.colis.pk}/retourner/")

        self.assertEqual(response.status_code, 400)

    def test_statistiques_reflètent_le_retrait(self):
        deposer_colis(self.colis, self.operateur)
        self.api_client.force_authenticate(self.operateur)

        avant = self.api_client.get("/api/statistiques/")
        self.assertEqual(avant.status_code, 200)
        self.assertEqual(avant.data["data"]["occupation_totale"], 1)

        retirer_colis(self.colis, self.colis.code_retrait, self.operateur)
        apres = self.api_client.get("/api/statistiques/")

        self.assertEqual(apres.status_code, 200)
        self.assertEqual(apres.data["data"]["occupation_totale"], 0)
        self.assertEqual(apres.data["data"]["colis_retires"], 1)
