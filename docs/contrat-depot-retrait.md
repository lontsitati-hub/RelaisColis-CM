# Contrat d'intégration — dépôt et retrait

Module `depots` (Kelsey). Ce document décrit comment le module de dépôt et de
retrait s'articule avec le module `colis` (Pool) et le module `relais`
(Danielle), et quelles règles métier il garantit.

Il suit le même principe que le contrat publié par le module `relais` dans
`backend/README.md` : chaque module expose un petit nombre de points d'entrée
stables, pour que les branches puissent être développées en parallèle puis
fusionnées sans se contredire.

> Ce document a d'abord été écrit **avant** que le module `colis` soit
> disponible, pour que Pool sache ce dont le dépôt et le retrait auraient
> besoin. Il a été mis à jour une fois `feature/colis` fusionné dans
> `feature/deposit-withdrawal`, pour décrire ce qui a réellement été
> implémenté plutôt que ce qui était seulement prévu.

## 1. Ce que le module `depots` utilise du modèle `Colis`

| Champ | Fourni par `colis` | Pourquoi le dépôt / retrait en a besoin |
|---|---|---|
| `reference` | `CharField(unique=True)`, générée automatiquement (`RC-XXXXXXXX`) | Identifier le colis dans les réponses JSON. |
| `client` | FK vers `accounts.User` (rôle `CLIENT`) | Tracer qui est le destinataire. |
| `relais` | FK vers `relais.PointRelais`, `on_delete=PROTECT` | Savoir quel relais occuper au dépôt et libérer au retrait, et quel responsable est habilité. |
| `statut` | `CharField(choices=Colis.Statut)` | Interdire les transitions illégales (voir § 3). |
| `code_retrait` | `CharField(unique=True)`, généré automatiquement (6 caractères) | Valeur comparée au code saisi par le responsable. |
| `code_actif` | `BooleanField(default=False)` | Distingue un code pas encore utilisable (colis pas encore déposé) d'un code utilisé ou invalidé. |

Le champ se nomme **`relais`**, pas `point_relais` comme envisagé initialement
— le code du module `depots` s'y réfère par ce nom (`colis.relais`,
`depots.permissions.EstResponsableDuRelais`).

## 2. Le code de retrait : une décision assumée du module `colis`

Le sujet liste `CodeRetrait` comme une entité séparée. Le module `colis` a
choisi de l'intégrer directement dans `Colis` (`code_retrait` + `code_actif`)
plutôt que de créer une table dédiée. Le module `depots` s'appuie sur ce choix
et ne crée pas de modèle `CodeRetrait` parallèle, ce qui aurait dupliqué la
donnée et désynchronisé les deux représentations.

Le code est généré par `colis` à la création du colis, mais **`code_actif`
vaut `False` jusqu'à la confirmation du dépôt** : le code existe dès
l'enregistrement, mais n'est utilisable pour un retrait qu'une fois le colis
effectivement déposé. `depots.services.deposer_colis` passe `code_actif` à
`True` ; `depots.services.retirer_colis` le repasse à `False` dans la même
transaction que le retrait, ce qui l'invalide immédiatement après usage.

La comparaison du code saisi est faite par `depots.securite.codes_correspondent`,
qui normalise la saisie (espaces, tirets, casse ignorés) et compare en temps
constant (`secrets.compare_digest`), pour qu'un code faux ne révèle rien par
le temps de réponse.

## 3. Transitions de statut

`Colis.Statut` a été étendu (dans `colis/models.py`) avec les deux valeurs
dont le module `depots` a besoin :

```text
ENREGISTRE  --(POST /api/colis/{id}/deposer/)-->  DEPOSE
DEPOSE      --(POST /api/colis/{id}/retirer/)-->  RETIRE
```

Toute autre transition est refusée par `depots.services` avec un message
explicite (traduit en `400` par la vue) :

- un colis `ENREGISTRE` ne peut pas être retiré directement ;
- un colis `DEPOSE` ne peut pas être déposé une seconde fois ;
- un colis `RETIRE` ne peut être ni redéposé ni retiré une seconde fois.

Les valeurs `EXPIRE` et `RETOURNE`, nécessaires au module `suivi` (Hakim),
restent à ajouter dans `Colis.Statut` par sa branche ; elles n'existent pas
encore.

## 4. Codes HTTP

Convention retenue, cohérente avec le reste du projet :

| Situation | Code |
|---|---|
| Dépôt ou retrait réussi | `201` (dépôt) / `200` (retrait) |
| Règle métier violée (mauvais statut, relais complet, code invalide) | `400` |
| Opérateur non habilité pour ce relais | `403` |
| Colis introuvable | `404` |

Un `400` est utilisé plutôt qu'un `409 Conflict` pour les transitions
interdites, par cohérence avec `relais.services`, qui lève la même
`django.core.exceptions.ValidationError` pour ses propres règles (relais
inactif ou complet) et que la vue traduit de la même façon.

## 5. Règles métier garanties par le module `depots`

- **Capacité.** Le dépôt appelle `relais.services.occuper_une_place` et le
  retrait `relais.services.liberer_une_place`, dans sa propre transaction. Un
  relais complet refuse donc tout nouveau dépôt, y compris si deux dépôts
  arrivent au même instant (verrouillage `select_for_update` côté `relais`).
- **Double dépôt impossible.** Le dépôt est refusé si le colis n'est pas au
  statut `ENREGISTRE`.
- **Code à usage unique.** Le code est invalidé (`code_actif = False`) dans la
  même transaction que le retrait. Si le retrait échoue après coup, la
  transaction est annulée et le code reste utilisable.
- **Opérateur habilité.** Seul le responsable du relais où le colis est
  stocké peut confirmer un dépôt ou valider un retrait
  (`depots.permissions.EstResponsableDuRelais`). L'administrateur est
  autorisé pour la reprise d'incident. Tout autre utilisateur ou tout
  responsable d'un **autre** relais reçoit un `403`.
- **Identité fonctionnelle tracée.** `depots.models.Depot` et
  `depots.models.Retrait` enregistrent l'opérateur (`confirme_par`) et
  l'horodatage de chaque opération.

## 6. Endpoints

```http
POST /api/colis/{id}/deposer/
Authorization: Bearer <token du responsable>
```

Réponse `201` :

```json
{"data": {"id": 1, "colis": 1, "confirme_par": 3, "date_depot": "2026-12-08T00:43:49Z"}}
```

```http
POST /api/colis/{id}/retirer/
Authorization: Bearer <token du responsable>
Content-Type: application/json

{"code": "WDK074"}
```

Réponse `200` :

```json
{"data": {"id": 1, "colis": 1, "confirme_par": 3, "date_retrait": "2026-12-08T00:43:58Z"}}
```

Ces deux routes sont déclarées dans `depots/urls.py` et incluses dans
`config/urls.py` à côté de celles du module `colis`.

## 7. Ce que le module `depots` expose aux autres modules

| Besoin | À utiliser |
|---|---|
| Vérifier qu'un utilisateur peut opérer sur un relais | `depots.permissions.est_responsable_du_relais(user, relais)` |
| Confirmer un dépôt par programme (hors API) | `depots.services.deposer_colis(colis, operateur)` |
| Confirmer un retrait par programme (hors API) | `depots.services.retirer_colis(colis, code_saisi, operateur)` |
| Comparer un code saisi à un code attendu | `depots.securite.codes_correspondent(saisi, attendu)` |

Le module `suivi` (Hakim) n'a pas besoin d'appeler le dépôt ou le retrait : il
observe les changements de statut du colis (par exemple via un signal
`post_save` sur `Colis`, ou en lisant `Depot`/`Retrait`) pour construire
l'historique.

## 8. Vérifié manuellement (scénario Akwa)

Le parcours de la soutenance a été rejoué de bout en bout contre le serveur
de développement : recherche du relais Akwa disponible, enregistrement du
colis, dépôt confirmé par `responsable_demo` (occupation 0 → 1), retrait avec
le code généré (`200`, occupation 1 → 0), puis une seconde tentative avec le
même code refusée (`400`, « Ce colis n'est pas disponible pour un retrait. »).

## 9. Points encore à trancher collectivement

1. Le délai d'expiration à partir de la date de disponibilité (module
   `suivi`), qui conditionne le refus de retrait d'un colis expiré.
2. Les valeurs `EXPIRE` et `RETOURNE` de `Colis.Statut` et le comportement du
   retour (libération de la place, archivage).
