# RelaisColis CM

Projet Django / Vue.js de gestion de points relais et de retrait sécurisé de colis.

## Équipe

- Danielle — gestion des points relais
- Pool — gestion des colis et génération du code unique
- Kelsey — dépôt et retrait
- Ryan — suivi, expiration, retours, statistiques et interface Vue.js
- Rayan — chef de projet, architecture, authentification, permissions et intégration

## Organisation

Le backend sera développé dans `backend/` et le frontend dans `frontend/`.

## Démarrage

Les instructions d'installation et de lancement du backend sont disponibles dans [`backend/README.md`](backend/README.md).
Les instructions du tableau de bord Vue.js sont disponibles dans [`frontend/README.md`](frontend/README.md).

## État actuel

Le socle Django comprend déjà :

- la route publique `/health/` ;
- l'authentification JWT ;
- les cinq rôles métier ;
- les permissions réutilisables ;
- les comptes de démonstration avec `python manage.py seed_demo`.

Le suivi opérationnel comprend également :

- l’historique chronologique des changements de statut ;
- l’expiration configurable des colis et la gestion des retours ;
- les endpoints de suivi et de statistiques ;
- le tableau de bord Vue.js connecté à l’API, avec mode aperçu local.

Le développement se fait par branches fonctionnelles et les contributions sont intégrées après vérification des tests.
