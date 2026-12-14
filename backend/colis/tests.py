from suivi.models import HistoriqueStatut
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from relais.models import PointRelais

from .models import Colis

User = get_user_model()


def liste(reponse):
    data = reponse.data
    return data["results"] if isinstance(data, dict) else data


class ColisTests(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            username="client1", password="x", role="CLIENT")
        self.autre_client = User.objects.create_user(
            username="client2", password="x", role="CLIENT")
        self.manager = User.objects.create_user(
            username="manager1", password="x", role="MANAGER")
        self.relais_actif = PointRelais.objects.create(
            nom="Relais Akwa", adresse="Rue 1", quartier="Akwa",
            horaires="8h-19h", capacite=5, actif=True)
        self.relais_inactif = PointRelais.objects.create(
            nom="Relais Ferme", adresse="Rue 2", quartier="Akwa",
            horaires="8h-19h", capacite=5, actif=False)
        self.client.force_authenticate(self.client_user)

    def creer(self, relais):
        return self.client.post("/api/colis/", {"relais": relais.id})

    def test_reference_generee_automatiquement(self):
        reponse = self.creer(self.relais_actif)
        self.assertEqual(reponse.status_code, 201)
        self.assertTrue(reponse.data["reference"].startswith("RC-"))

    def test_code_genere_statut_initial_et_inactif(self):
        reponse = self.creer(self.relais_actif)
        self.assertEqual(len(reponse.data["code_retrait"]), 6)
        self.assertEqual(reponse.data["statut"], "ENREGISTRE")
        self.assertFalse(Colis.objects.get().code_actif)

    def test_deux_colis_ont_des_codes_differents(self):
        a = Colis.objects.create(client=self.client_user, relais=self.relais_actif)
        b = Colis.objects.create(client=self.client_user, relais=self.relais_actif)
        self.assertNotEqual(a.code_retrait, b.code_retrait)
        self.assertNotEqual(a.reference, b.reference)

    def test_affectation_a_un_relais_actif(self):
        self.assertEqual(self.creer(self.relais_actif).status_code, 201)

    def test_refus_affectation_relais_inactif(self):
        self.assertEqual(self.creer(self.relais_inactif).status_code, 400)
        self.assertEqual(Colis.objects.count(), 0)

    def test_client_ne_voit_pas_les_colis_dautrui(self):
        Colis.objects.create(client=self.autre_client, relais=self.relais_actif)
        self.assertEqual(len(liste(self.client.get("/api/colis/"))), 0)

    def test_acces_refuse_sans_connexion(self):
        self.client.force_authenticate(None)
        reponse = self.client.get("/api/colis/")
        self.assertIn(reponse.status_code, (401, 403))

    def test_code_masque_pour_le_gestionnaire(self):
        self.client.force_authenticate(self.manager)
        reponse = self.client.post(
            "/api/colis/",
            {"relais": self.relais_actif.id, "client": self.client_user.id})
        self.assertEqual(reponse.status_code, 201)
        self.assertNotIn("code_retrait", reponse.data)

class SuiviColisApiTests(APITestCase):

    def setUp(self):
        self.client_user = User.objects.create_user(
            username="client_suivi",
            password="x",
            role="CLIENT"
        )

        self.autre_client = User.objects.create_user(
            username="autre_client_suivi",
            password="x",
            role="CLIENT"
        )

        self.relais = PointRelais.objects.create(
            nom="Relais Suivi",
            adresse="Rue 1",
            quartier="Akwa",
            horaires="8h-19h",
            capacite=5,
            actif=True
        )

        self.colis = Colis.objects.create(
            client=self.client_user,
            relais=self.relais
        )

        self.client.force_authenticate(self.client_user)

        self.url = f"/api/colis/{self.colis.id}/historique/"

    def test_client_consulte_historique_de_son_colis(self):
        HistoriqueStatut.objects.create(
            colis=self.colis,
            ancien_statut=None,
            nouveau_statut="ENREGISTRE",
            modifie_par=self.client_user,
            description="Création du colis."
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["colis"], self.colis.reference)
        self.assertEqual(len(response.data["historique"]), 1)

    def test_historique_contient_date_heure_et_auteur(self):
        HistoriqueStatut.objects.create(
            colis=self.colis,
            ancien_statut=None,
            nouveau_statut="ENREGISTRE",
            modifie_par=self.client_user,
            description="Création du colis."
        )

        response = self.client.get(self.url)

        evenement = response.data["historique"][0]

        self.assertIn("date", evenement)
        self.assertIn("heure", evenement)
        self.assertIn("auteur", evenement)
        self.assertIn("statut", evenement)
        self.assertIn("description", evenement)

    def test_historique_est_classe_par_ordre_chronologique(self):
        HistoriqueStatut.objects.create(
            colis=self.colis,
            ancien_statut=None,
            nouveau_statut="ENREGISTRE",
            modifie_par=self.client_user,
            description="Création du colis."
        )

        HistoriqueStatut.objects.create(
            colis=self.colis,
            ancien_statut="ENREGISTRE",
            nouveau_statut="DEPOSE",
            modifie_par=self.client_user,
            description="Dépôt du colis."
        )

        response = self.client.get(self.url)

        historique = response.data["historique"]

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(historique), 2)
        self.assertEqual(historique[0]["statut"], "ENREGISTRE")
        self.assertEqual(historique[1]["statut"], "DEPOSE")

    def test_client_ne_peut_pas_consulter_historique_autrui(self):
        autre_colis = Colis.objects.create(
            client=self.autre_client,
            relais=self.relais
        )

        url = f"/api/colis/{autre_colis.id}/historique/"

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_historique_refuse_un_utilisateur_non_connecte(self):
        self.client.force_authenticate(None)

        response = self.client.get(self.url)

        self.assertIn(response.status_code, (401, 403))