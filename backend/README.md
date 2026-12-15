# Backend RelaisColis CM

Backend Django REST Framework du projet RelaisColis CM.

## Installation

Depuis le dossier `backend/` :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
```

## Configuration et sécurité

La configuration sensible est fournie par des variables d’environnement. Copier
`.env.example` vers `.env` pour un environnement local, puis adapter les valeurs
si nécessaire. Le fichier `.env` est ignoré par Git.

```bash
cp .env.example .env
```

En développement, `DJANGO_SECRET_KEY` peut rester vide et une clé locale
insecure sera utilisée automatiquement. En production, il faut obligatoirement
définir une clé secrète et utiliser `DJANGO_ENV=production` : l’application
refusera de démarrer si `DJANGO_SECRET_KEY` est absente.

Exemple de génération d’une clé :

```bash
python -c "from secrets import token_urlsafe; print(token_urlsafe(50))"
```

Ne jamais publier la vraie clé secrète, un fichier `.env` ou un mot de passe de
production dans le dépôt.

Sous Windows, l’activation du venv peut se faire avec :

```powershell
.venv\Scripts\activate
```

## Vérification de l’installation

```bash
python manage.py check
python manage.py test accounts core relais
```

## Lancement du serveur

```bash
python manage.py runserver
```

L’API sera disponible à l’adresse `http://127.0.0.1:8000/`.

Pour obtenir un environnement local immédiatement exploitable par le frontend, exécuter après les migrations :

```bash
python manage.py seed_demo
python manage.py seed_relais
python manage.py seed_depots
```

Sans `migrate`, les routes des modules fusionnés peuvent répondre en erreur `500` car leurs tables SQLite n’existent pas encore. Sans les trois commandes de données, l’API reste fonctionnelle mais les listes de colis et de relais sont vides.

## Données de démonstration

Créer les neuf utilisateurs de démonstration (cinq comptes historiques et quatre comptes nominatifs) :

```bash
python manage.py seed_demo
```

La commande est idempotente : elle peut être exécutée plusieurs fois sans créer de doublons.

Pour réinitialiser les mots de passe de démonstration :

```bash
python manage.py seed_demo --reset-password
```

Le mot de passe local par défaut est `Demo123!`. Il ne doit pas être utilisé en production. Pour choisir un autre mot de passe pendant l’exécution :

```bash
RELAISCOLIS_DEMO_PASSWORD='mot-de-passe-local' python manage.py seed_demo --reset-password
```

## Rôles de démonstration

| Nom d’utilisateur | Rôle |
|---|---|
| `admin_demo` | Administrateur |
| `gestionnaire_demo` | Gestionnaire |
| `responsable_demo` | Responsable de relais |
| `client_demo` | Client |
| `livreur_demo` | Livreur |
| `rayan` | Administrateur |
| `danielle` | Gestionnaire |
| `rayan` | Administrateur et responsable de relais |
| `pool` | Client |
| `kelsey` | Livreur |

## Endpoints disponibles

### Vérification de santé

```http
GET /health/
```

Cette route est publique et retourne l’état de l’API et de la base de données.

### Obtenir un token JWT

```http
POST /api/auth/token/
Content-Type: application/json
```

Corps de la requête :

```json
{
  "username": "client_demo",
  "password": "Demo123!"
}
```

Réponse :

```json
{
  "refresh": "<refresh-token>",
  "access": "<access-token>"
}
```

### Renouveler un token

```http
POST /api/auth/token/refresh/
Content-Type: application/json
```

```json
{
  "refresh": "<refresh-token>"
}
```

### Consulter le profil courant

```http
GET /api/auth/me/
Authorization: Bearer <access-token>
```

Réponse :

```json
{
  "data": {
    "id": 1,
    "username": "client_demo",
    "email": "client.demo@relaiscolis.local",
    "first_name": "Client",
    "last_name": "Demo",
    "role": "CLIENT",
    "role_label": "Client"
  }
}
```

## Test rapide avec curl

```bash
curl http://127.0.0.1:8000/health/

TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"client_demo","password":"Demo123!"}' \
  | python -c 'import json,sys; print(json.load(sys.stdin)["access"])')

curl http://127.0.0.1:8000/api/auth/me/ \
  -H "Authorization: Bearer $TOKEN"
```

## Points relais

### Données de démonstration des relais

Après `seed_demo` (qui crée `rayan`, responsable de l’administration et des opérations de relais) :

```bash
python manage.py seed_relais
```

La commande crée ou met à jour les quatre relais de Douala, sans doublon :

| Relais | Quartier | Capacité | État |
|---|---|---|---|
| Relais Akwa Centre | Akwa | 20 | actif, géré par `rayan` |
| Relais Akwa Nord | Akwa | 10 | inactif |
| Relais Bonapriso | Bonapriso | 15 | actif |
| Relais Bonamoussadi | Bonamoussadi | 25 | actif |

### Endpoints

Toutes les routes demandent un token JWT. La consultation est ouverte à tout utilisateur connecté ; la création et la modification sont réservées à l’administrateur et au gestionnaire.

```http
GET   /api/relais/                          # relais actifs
GET   /api/relais/?quartier=Akwa            # recherche par quartier
GET   /api/relais/?quartier=Akwa&disponible=true   # relais actifs avec de la place
GET   /api/relais/?inclure_inactifs=true    # gestionnaires : inclut les relais inactifs
GET   /api/relais/<id>/                     # détail
POST  /api/relais/                          # création
PATCH /api/relais/<id>/                     # modification
```

Exemple de réponse pour `GET /api/relais/?quartier=Akwa&disponible=true` :

```json
{
  "data": [
    {
      "id": 1,
      "nom": "Relais Akwa Centre",
      "adresse": "Boulevard de la Liberté",
      "quartier": "Akwa",
      "ville": "Douala",
      "repere": "En face de la pharmacie du Centre",
      "horaires": "Lun-Sam 8h-19h",
      "telephone": "+237 690 00 00 01",
      "capacite": 20,
      "occupation": 0,
      "places_disponibles": 20,
      "est_disponible": true,
      "actif": true,
      "responsable": 3
    }
  ]
}
```

Le champ `occupation` est en lecture seule dans l’API : il change uniquement lors des dépôts et retraits.

### Permissions

| Action | Admin | Gestionnaire | Responsable | Client | Livreur |
|---|---|---|---|---|---|
| Lister / consulter les relais actifs | oui | oui | oui | oui | oui |
| Voir les relais inactifs | oui | oui | non | non | non |
| Créer / modifier | oui | oui | non | non | non |
| Supprimer | non | non | non | non | non |

Un relais n’est jamais supprimé : on le désactive (`"actif": false`) pour garder l’historique des colis.

### Intégration avec les colis, dépôts et retraits

Le module `relais` expose ce contrat aux autres modules :

| Besoin | À utiliser |
|---|---|
| Choisir un relais pour un colis | `PointRelais.objects.disponibles()` (actifs avec de la place) |
| Refuser l’affectation à un relais inactif ou complet | `relais.verifier_disponibilite()` lève une `ValidationError` |
| Dépôt d’un colis | `relais.services.occuper_une_place(relais)` |
| Retrait ou retour d’un colis | `relais.services.liberer_une_place(relais)` |

`occuper_une_place` et `liberer_une_place` s’exécutent dans une transaction, verrouillent la ligne du relais (`select_for_update`) et modifient l’occupation par une requête SQL conditionnelle. Deux dépôts simultanés ne peuvent donc pas dépasser la capacité. Elles peuvent être appelées à l’intérieur de la transaction du dépôt : si le dépôt échoue ensuite, l’occupation est annulée avec lui.

Pour la clé étrangère `Colis.relais`, `on_delete=models.PROTECT` est recommandé, puisque les relais ne sont jamais supprimés.

## Colis

Le module `colis` crée un colis avec une référence et un code de retrait générés automatiquement, affecté à un relais actif.

### Endpoints

```http
POST /api/colis/          # enregistrer un colis (client, ou gestionnaire pour un client donné)
GET  /api/colis/          # liste filtrée selon le rôle
GET  /api/colis/<id>/
```

Le code de retrait n'apparaît dans la réponse que pour le client propriétaire du colis ; il est masqué pour les autres rôles.

## Dépôt et retrait

Le module `depots` confirme le dépôt d'un colis dans son relais puis valide son retrait à l'aide du code généré par le module `colis`. Le détail des décisions de conception est dans [`docs/contrat-depot-retrait.md`](../docs/contrat-depot-retrait.md).

### Endpoints

```http
POST /api/colis/<id>/deposer/           # confirme le dépôt
POST /api/colis/<id>/retirer/           # valide le code et confirme le retrait
Content-Type: application/json
{"code": "WDK074"}
```

Les deux routes sont réservées au responsable du relais où le colis est stocké (ou à l'administrateur). Un responsable d'un autre relais reçoit un `403`.

### Règles

- Un colis ne peut être déposé que depuis le statut `ENREGISTRE`, et retiré que depuis `DEPOSE`.
- Le dépôt occupe une place via `relais.services.occuper_une_place` : un relais complet refuse le dépôt (`400`).
- Le retrait libère une place via `relais.services.liberer_une_place` et invalide le code dans la même transaction.
- Le code est comparé en temps constant et normalisé (espaces, tirets, casse ignorés), pour tolérer une saisie manuelle par le responsable.

### Exemple (scénario Akwa)

```bash
# Dépôt confirmé par le responsable du relais
curl -X POST http://127.0.0.1:8000/api/colis/1/deposer/ -H "Authorization: Bearer $TOKEN_RESPONSABLE"

# Retrait avec le code reçu par le client
curl -X POST http://127.0.0.1:8000/api/colis/1/retirer/ \
  -H "Authorization: Bearer $TOKEN_RESPONSABLE" -H 'Content-Type: application/json' \
  -d '{"code": "WDK074"}'

# Une seconde tentative avec le même code échoue avec un 400
```

### Données de démonstration

Après `seed_demo` et `seed_relais` :

```bash
python manage.py seed_depots
```

La commande est rejouable : elle supprime d'abord ses propres données avant de les recréer, puis génère 12 colis répartis sur trois états :

| État | Nombre | Détail |
|---|---|---|
| `ENREGISTRE` | 6 | Pas encore déposés |
| `DEPOSE` | 4 | Code encore utilisable, prêts pour une démonstration de retrait |
| `RETIRE` | 2 | Code déjà invalidé |

Elle crée aussi un relais dédié, **Relais Demo Complet** (capacité 1, déjà occupée à 100 %), pour pouvoir démontrer en direct le refus d'un nouveau dépôt — utile pour la modification imposée en soutenance (« relais complet »).

Elle ne simule pas de colis expiré ou retourné automatiquement ; ces scénarios doivent être déclenchés par les services du module `suivi`.

## Architecture actuelle

```text
backend/
├── accounts/       # Utilisateur, rôles, JWT et permissions
├── core/           # Endpoint /health/
├── relais/         # Points relais : modèle, recherche, capacité
├── colis/          # Colis : référence, code de retrait, affectation au relais
├── depots/         # Dépôt, retrait et sécurité du code
├── config/         # Configuration Django et routes principales
├── manage.py
└── requirements.txt
```

Les fonctionnalités `suivi` et `statistiques` sont fournies par le module `suivi` et sont intégrées dans la branche `develop`.
