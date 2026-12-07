# Contrat d'intégration — dépôt et retrait

Module `depots` (Kelsey). Ce document décrit ce que le module de dépôt et de
retrait **attend** du module `colis` (Pool), ce qu'il **garantit** en retour, et
les règles métier qu'il fait respecter.

Il suit le même principe que le contrat publié par le module `relais` dans
`backend/README.md` : chaque module expose un petit nombre de points d'entrée
stables, pour que les branches puissent être développées en parallèle puis
fusionnées sans se contredire.

## 1. Ce que le module `depots` attend du modèle `Colis`

| Champ | Type attendu | Pourquoi le dépôt / retrait en a besoin |
|---|---|---|
| `reference` | `CharField(unique=True)` | Identifier le colis dans les réponses JSON et les messages d'erreur, sans exposer la clé primaire. |
| `client` | FK vers `accounts.User` (rôle `CLIENT`) | Vérifier que seul le destinataire peut retirer, et tracer le retrait. |
| `point_relais` | FK vers `relais.PointRelais`, `on_delete=PROTECT` | Savoir quel relais doit être occupé au dépôt et libéré au retrait, et quel responsable est habilité. |
| `statut` | `CharField(choices=...)` | Interdire les transitions illégales (voir § 3). |

Le champ `point_relais` est **obligatoire au moment du dépôt**. Si le projet
autorise la création d'un colis sans relais choisi, le dépôt le refusera avec
un `400`.

## 2. Ce que le module `depots` attend du code de retrait

Le code est **généré par le module `colis`** dès l'enregistrement (§ 3.3 de la
répartition). Le module `depots` ne le génère jamais : il le **vérifie**,
l'**invalide** et en **trace** l'usage.

Pour que la vérification soit sûre, le code de retrait doit respecter :

1. **Un seul code actif par colis.** La réutilisation d'un code est refusée en
   consultant son état, pas en comparant des chaînes dispersées dans le code.
2. **Un état explicite** permettant de distinguer « jamais utilisé », « déjà
   utilisé » et « invalidé » (colis expiré ou retourné). Un booléen
   `utilise` plus une date `date_utilisation` suffisent.
3. **Une comparaison insensible à la casse et aux espaces**, parce que le code
   est recopié à la main par le responsable du relais. La normalisation est
   faite par `depots.securite.normaliser_code`.

Le module `depots` ne suppose **rien** sur le format du code (longueur,
alphabet, chiffres ou lettres) : ce choix appartient au module `colis`.

## 3. Transitions de statut effectuées par le module `depots`

Le module `depots` ne fait évoluer le statut d'un colis que sur ces deux
transitions, et refuse toutes les autres avec un `409 Conflict` :

```text
ENREGISTRE  --(POST /api/colis/{id}/deposer/)-->  DEPOSE
DEPOSE      --(POST /api/colis/{id}/retirer/)-->  RETIRE
```

Conséquences directes, à faire valoir côté `colis` :

- un colis `ENREGISTRE` **ne peut pas** être retiré : le code existe, mais il
  n'est utilisable qu'après le dépôt et sa confirmation ;
- un colis `RETIRE` ne peut être ni redéposé ni retiré une seconde fois ;
- un colis `EXPIRE` ou `RETOURNE` n'est plus retirable (règle portée par le
  module `suivi`, mais vérifiée aussi au retrait).

Les noms exacts des valeurs de statut restent à valider collectivement. Le
module `depots` les lit depuis le module `colis` et ne les redéfinit pas.

## 4. Règles métier garanties par le module `depots`

- **Capacité.** Le dépôt appelle `relais.services.occuper_une_place` et le
  retrait `relais.services.liberer_une_place`, dans sa propre transaction. Un
  relais complet refuse donc tout nouveau dépôt, y compris si deux livreurs
  déposent au même instant.
- **Double dépôt impossible.** Le dépôt est refusé si le colis n'est pas au
  statut `ENREGISTRE`, ce qui empêche d'occuper deux places avec un seul colis.
- **Code à usage unique.** Le code est invalidé dans la même transaction que le
  retrait. Si le retrait échoue, le code reste utilisable.
- **Opérateur habilité.** Seul le responsable du point relais où le colis est
  stocké peut confirmer un dépôt ou valider un retrait. L'administrateur est
  autorisé pour la reprise d'incident. Tout autre utilisateur reçoit un `403`.
- **Identité fonctionnelle tracée.** Le dépôt et le retrait enregistrent
  l'opérateur qui a confirmé l'opération et l'horodatage.

## 5. Ce que le module `depots` expose aux autres modules

| Besoin | À utiliser |
|---|---|
| Vérifier qu'un utilisateur peut opérer sur un relais | `depots.permissions.est_responsable_du_relais(user, relais)` |
| Comparer un code saisi à un code attendu | `depots.securite.codes_correspondent(saisi, attendu)` |
| Normaliser un code saisi à la main | `depots.securite.normaliser_code(valeur)` |

Le module `suivi` (Hakim) n'a pas besoin d'appeler le dépôt ou le retrait : il
observe les changements de statut du colis pour construire l'historique.

## 6. Points à trancher en réunion de conception

1. Les valeurs exactes du champ `statut` et leur libellé affiché.
2. Le format du code de retrait (le module `depots` s'adapte, mais le format
   doit être figé avant les premières migrations).
3. Le délai d'expiration à partir de la date de disponibilité, qui conditionne
   le refus de retrait d'un colis expiré.
