# Frontend RelaisColis CM

Interface Vue 3 du centre de pilotage RelaisColis CM.

## Lancer en développement

Depuis le dossier `frontend/` :

```bash
npm install
npm run dev
```

L’interface est disponible sur `http://localhost:5173`. Le proxy Vite redirige les appels `/api` vers Django sur `http://127.0.0.1:8000`.

## Compiler pour production

```bash
npm run build
```

Le résultat est généré dans `frontend/dist/`, dossier ignoré par Git.

## Connexion à l’API

Le bouton de connexion accepte un token JWT obtenu auprès du backend. En l’absence de token, l’application démarre en **mode aperçu local** avec des données de démonstration afin de permettre la vérification visuelle des écrans.

Les principaux écrans sont :

- **Tableau de bord** : synthèse opérationnelle, activité récente et alertes ;
- **Colis** : registre des colis, statut courant et accès au suivi chronologique ;
- **Points relais** : occupation, capacité et disponibilité des relais ;
- **Analyses** : indicateurs de capacité, expiration, retours et répartition par statut.
