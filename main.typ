#import "report-theme.typ": report-accent, report-theme

#show: report-theme.with(
  title: "RelaisColis CM",
  author: "Équipe RelaisColis CM",
  rhythm: "report",
  running-header: true,
)

// ---------- Page de titre ----------
#page(margin: (top: 30%, x: 2.2cm), numbering: none, header: none)[
  #set par(first-line-indent: 0em)
  #align(center)[
    #text(size: 27pt, weight: "bold", fill: report-accent)[RelaisColis CM]
    #v(0.6em)
    #text(size: 15pt, fill: luma(80))[Répartition de l'équipe et organisation du projet]
    #v(2em)
    #line(length: 40%, stroke: 0.5pt + luma(160))
    #v(2em)
    #text(size: 12pt)[
      Équipe : Danielle · Pool · Kelsey · Hakim · Rayan (chef) \
      Projet Django / Vue.js — Gestion de points relais et retrait sécurisé \
      #datetime.today().display("[day]/[month]/[year]")
    ]
  ]
]

// ---------- Sommaire ----------
#page(numbering: none, header: none)[
  #outline(title: [Sommaire], indent: 1.5em)
]

#counter(page).update(1)

= 1. Objet du document

Ce document formalise l'organisation de l'équipe chargée de réaliser le projet *RelaisColis CM*. Il précise la responsabilité de chaque membre, les fonctionnalités qui lui sont attribuées, les tests attendus et la manière dont les contributions seront intégrées.

L'objectif est que chaque étudiant puisse présenter une fonctionnalité identifiable, le code correspondant, un test automatisé et ses commits Git.

= 2. Rappel du projet

RelaisColis CM est une application de gestion de livraisons dans des points relais. Le client choisit un relais, le colis y est affecté puis déposé par un livreur. Après confirmation par le responsable du relais, le client retire son colis avec un code unique à usage unique.

Le parcours de démonstration principal est :

#enum(
  [Le client recherche un relais disponible dans le quartier d'Akwa.],
  [Il choisit le relais et enregistre un colis.],
  [Le système génère automatiquement une référence et un code de retrait uniques.],
  [Le livreur dépose le colis et le responsable confirme le dépôt.],
  [Le client retire le colis avec son code.],
  [Une seconde tentative avec le même code est refusée.],
)

= 3. Répartition de l'équipe

#table(
  columns: (1.2fr, 1.6fr, 3fr),
  inset: 8pt,
  align: (left, left, left),
  fill: (_, row) => if row == 0 { report-accent.lighten(70%) } else if calc.even(row) { luma(246) } else { white },
  [*Membre*], [*Domaine principal*], [*Livrable individuel à présenter*],
  [Rayan (chef)], [Coordination, architecture, authentification], [Rôles, permissions et intégration générale],
  [Danielle], [Gestion des points relais], [Recherche des relais et contrôle de la capacité],
  [Pool], [Gestion des colis et code unique], [Création d'un colis avec génération automatique du code],
  [Kelsey], [Dépôt, retrait et sécurité], [Retrait sécurisé avec code à usage unique],
  [Hakim], [Suivi, expiration, statistiques et Vue.js], [Suivi d'un colis et tableau de bord],
)

== 3.1. Rayan — chef de projet et intégration

Rayan coordonne l'équipe et veille à la cohérence de l'architecture. Il initialise le projet, organise les branches Git, supervise l'authentification et les permissions, puis intègre les fonctionnalités développées par les autres membres.

*Responsabilités :*
- définir l'architecture générale Django / Vue.js ;
- configurer le dépôt Git, les branches et les règles d'intégration ;
- mettre en place l'authentification et les rôles ;
- superviser la route `/health/` et la configuration générale ;
- préparer la démonstration finale et vérifier le scénario complet.

*Tests à présenter :* utilisateur non authentifié refusé, rôle non autorisé refusé et accès autorisé selon le rôle.

*Exemples de commits :* `chore: initialize Django project`, `feat: configure authentication and user roles`, `test: verify role-based permissions`.

== 3.2. Danielle — gestion des points relais

Danielle prend en charge le modèle `PointRelais` et les fonctionnalités liées aux relais.

*Responsabilités :*
- créer, modifier et consulter les points relais ;
- gérer le quartier, le repère, les horaires et la capacité ;
- rechercher les relais par quartier ;
- afficher les relais actifs et disponibles ;
- préparer les données de démonstration des quatre relais.

*Tests à présenter :* recherche par quartier, exclusion d'un relais inactif, refus d'un relais complet et validation d'une capacité strictement positive.

*Exemples de commits :* `feat: create relay point model`, `feat: add relay search by neighborhood`, `test: reject inactive and full relay points`.

== 3.3. Pool — gestion des colis et génération du code unique

Pool développe le modèle `Colis`, l'enregistrement des colis et la génération automatique de leurs identifiants.

Chaque colis doit recevoir lors de sa création :

- une référence unique pour le suivi ;
- un code de retrait unique associé exclusivement au colis ;
- un statut initial `ENREGISTRE`.

Le code est généré dès l'enregistrement, mais il ne peut être utilisé pour retirer le colis qu'après son dépôt et sa confirmation. Il doit être invalidé immédiatement après un retrait réussi.

*Responsabilités :* créer un colis, associer le client, affecter le colis à un relais valide et gérer les statuts initiaux.

*Tests à présenter :* référence générée automatiquement, code généré automatiquement, unicité de deux codes, affectation à un relais actif et refus d'une affectation vers un relais inactif.

*Exemples de commits :* `feat: create package model`, `feat: generate unique pickup code on package creation`, `test: verify unique pickup code generation`.

== 3.4. Kelsey — dépôt, retrait et sécurité du code

Kelsey implémente le workflow opérationnel du dépôt et du retrait.

*Responsabilités :*
- confirmer les dépôts ;
- vérifier la capacité du relais dans une transaction ;
- empêcher les doubles dépôts ;
- vérifier le code fourni lors du retrait ;
- vérifier que l'opérateur est responsable du relais ;
- invalider le code après utilisation ;
- mettre à jour l'occupation après le retrait.

*Tests à présenter :* dépôt accepté s'il reste une place, dépôt refusé si le relais est complet, code incorrect refusé, code réutilisé refusé, opérateur non autorisé refusé et occupation diminuée après retrait.

*Exemples de commits :* `feat: implement package deposit workflow`, `feat: validate one-time pickup code`, `test: reject reused and invalid pickup codes`.

== 3.5. Hakim — suivi, expiration, statistiques et Vue.js

Hakim prend en charge la traçabilité et l'interface utilisateur.

*Responsabilités :*
- créer l'historique des changements de statut ;
- afficher le suivi chronologique d'un colis ;
- détecter les colis expirés ;
- gérer les retours ;
- développer les indicateurs d'occupation ;
- réaliser les écrans Vue.js et les connecter à l'API.

*Tests à présenter :* historique créé lors d'un changement de statut, colis expiré signalé, colis expiré non retirable, statistiques mises à jour après retrait et client empêché de consulter le colis d'un autre client.

*Exemples de commits :* `feat: add package status history`, `feat: implement expired package processing`, `feat: create Vue tracking dashboard`, `test: verify package expiration and tracking`.

= 4. Organisation technique commune

== 4.1. Stack recommandée

#table(
  columns: (1.7fr, 4fr),
  inset: 8pt,
  fill: (_, row) => if row == 0 { report-accent.lighten(70%) } else { white },
  [*Élément*], [*Choix*],
  [Backend], [Django + Django REST Framework],
  [Frontend], [Vue.js],
  [Base de données], [SQLite pour le prototype, PostgreSQL pour une version complète],
  [Authentification], [JWT ou Token Authentication],
  [Documentation API], [OpenAPI / Swagger],
  [Tests], [pytest + pytest-django ou tests Django],
  [Démonstration], [Postman ou outil équivalent],
)

== 4.2. Branches Git

Les branches suivantes sont recommandées :

```text
main
 develop
 feature/auth-permissions
 feature/relay-management
 feature/package-management
 feature/deposit-withdrawal
 feature/tracking-dashboard
```

Chaque membre travaille sur sa branche et soumet des commits ciblés. Les messages doivent décrire précisément la contribution, par exemple :

```text
feat: add package creation endpoint
test: reject withdrawal with invalid code
fix: prevent deposits when relay is full
```

= 5. Dépendances et ordre de réalisation

#enum(
  [Rayan initialise le projet, l'authentification et les permissions de base.],
  [Danielle finalise le modèle et les endpoints des points relais.],
  [Pool ajoute le modèle des colis et la génération du code unique.],
  [Kelsey utilise les modèles précédents pour développer le dépôt et le retrait.],
  [Hakim ajoute le suivi, les retours, les statistiques et les écrans Vue.js.],
  [Rayan intègre les branches et valide le scénario complet de soutenance.],
)

Les noms des modèles, les valeurs des statuts, les relations entre les tables, le format du code, le délai d'expiration et la règle de mise à jour de l'occupation doivent être décidés collectivement avant les premières migrations.

= 6. Réunions et contrôles d'intégration

== 6.1. Réunion de conception

L'équipe valide les modèles `Utilisateur`, `Client`, `PointRelais`, `ResponsableRelais`, `Colis`, `Depot`, `CodeRetrait`, `Retrait` et `HistoriqueStatut`. Elle fixe aussi les permissions de chaque rôle et les transitions autorisées des colis.

== 6.2. Réunion d'intégration

L'équipe vérifie la compatibilité des migrations Django, les noms des routes, la structure des réponses JSON, les permissions et les appels effectués par Vue.js.

== 6.3. Répétition de soutenance

La répétition doit exécuter sans intervention extérieure le scénario suivant :

```text
Client → choisit Akwa
       → enregistre un colis et reçoit un code unique
Livreur → dépose le colis
Responsable → confirme le dépôt
Client → retire avec le code
Client → réessaie avec le même code
API → refuse la deuxième tentative
```

= 7. Planning de livraison

#table(
  columns: (1fr, 2.3fr, 3.1fr),
  inset: 8pt,
  fill: (_, row) => if row == 0 { report-accent.lighten(70%) } else if calc.even(row) { luma(246) } else { white },
  [*Étape*], [*Travail principal*], [*Résultat attendu*],
  [Semaine 1], [Conception, modèles, rôles, route `/health/`], [Première réponse JSON et diagrammes validés],
  [Semaine 2], [API, authentification, permissions, dépôt, retrait et tests], [Démonstration Postman des cas normaux et des refus],
  [Semaine 3], [Écrans Vue.js, intégration, statistiques et documentation], [Parcours complet exécutable sans intervention],
)

= 8. Critères de réussite de l'équipe

Le projet sera considéré comme prêt lorsque :

- les cinq membres disposent chacun d'une fonctionnalité et d'un test identifiables ;
- les rôles et permissions sont contrôlés dans le backend ;
- chaque colis possède une référence et un code uniques dès son enregistrement ;
- le code ne peut être utilisé qu'une seule fois ;
- la capacité des relais est respectée, y compris en cas d'opérations simultanées ;
- les dépôts, retraits, expirations et retours sont historisés ;
- au moins huit tests automatisés passent ;
- les trois écrans Vue.js sont reliés à l'API ;
- le scénario Akwa se termine par le refus de la deuxième tentative de retrait ;
- la documentation permet à un professeur de lancer le projet et de vérifier les réponses JSON.

#align(center)[
  #v(1em)
  #text(weight: "bold", fill: report-accent)[Répartition validée pour l'équipe RelaisColis CM]
]
