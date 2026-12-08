# RelaisColis CM

Projet Django / Vue.js de gestion de points relais et de retrait sécurisé de colis.

## Équipe

- Danielle — gestion des points relais
- Pool — gestion des colis et génération du code unique
- Kelsey — dépôt et retrait
- Hakim — suivi, expiration, statistiques et Vue.js
- Rayan — chef de projet, architecture, authentification, permissions et intégration

## Organisation

Le backend sera développé dans `backend/` et le frontend dans `frontend/`.

## Démarrage

Les instructions d'installation et de lancement du backend sont disponibles dans [`backend/README.md`](backend/README.md).

## État actuel

Le socle Django comprend déjà :

- la route publique `/health/` ;
- l'authentification JWT ;
- les cinq rôles métier ;
- les permissions réutilisables ;
- les comptes de démonstration avec `python manage.py seed_demo`.

Le développement se fait par branches fonctionnelles et les contributions sont intégrées après vérification des tests.
