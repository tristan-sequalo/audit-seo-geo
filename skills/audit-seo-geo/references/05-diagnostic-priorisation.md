# Diagnostic et priorisation

## 1. Calculer

```
python3 scripts/gsc_analyze.py --queries donnees/requetes-28j.csv --pages donnees/pages-28j.csv \
  --dates donnees/jours-90j.csv --brand "marque|variante" --clusters donnees/clusters.json \
  --deploys "AAAA-MM-JJ:v3,AAAA-MM-JJ:v4" --out donnees/stats
```
(ou `--export <zip>` à la place des trois fichiers). Écrire `clusters.json` soi même à partir de la lecture des requêtes : un objet ordonné `{"Nom": "regex"}`, la marque en premier, un cluster par intention, `"Autres": "."` en dernier. Le regroupement automatique n'est qu'un repli.

Vérifier d'abord que les totaux de `stats.md` correspondent aux cartes de la Search Console.

## 2. Lire les statistiques comme une agence

| Statistique | Question à laquelle elle répond |
|---|---|
| Évolution clics, impressions, CTR, position | Le site progresse-t-il ? |
| Pente quotidienne, R², 7 derniers jours vs 7 premiers | La progression est-elle régulière ou faite d'un pic ? |
| Effet des mises en ligne (7 jours avant/après) | Quelles versions ont produit un effet ? (corrélation, pas preuve) |
| Indice jour de semaine | Rythme B2B (creux du week end) : utile pour lire les variations |
| Marque vs hors marque, part des clics hors marque | Le site attire-t-il au delà de ceux qui le connaissent déjà ? |
| Part des requêtes anonymisées | Quelle part du trafic les tableaux de requêtes expliquent vraiment |
| Répartition des positions pondérée par les impressions | Où se trouve la visibilité : top 3, page 1, page 2, au delà |
| CTR observé vs CTR repère par tranche | Titres et descriptions à retravailler |
| Concentration (top 1, 3, 10, Gini) | Dépendance à quelques pages |
| Nouvelles pages vs pages existantes | La croissance vient-elle des nouveautés ou des pages en place ? |
| Requêtes nouvelles et perdues | Élargissement ou érosion du champ sémantique |
| Clusters (impressions, part, position, potentiel) | Où investir |
| Gisement de clics en position 3 | Ordre de grandeur du gain si les requêtes en position d'attaque montent |

Repère de CTR : médianes hors marque SE Ranking 2026 pour les positions 1 à 3 (9 %, 4 %, 3 %), positions 4 à 10 extrapolées, paramétrable avec `--ctr-curve`. Les aperçus IA font baisser fortement les CTR : présenter tout potentiel comme un ordre de grandeur.

Faible volume : en dessous de 20 impressions par période, une variation n'est pas significative. Le script le signale ; ne pas en tirer de conclusion.

## 3. Les huit situations et l'action qui va avec

| Situation | Détection | Action |
|---|---|---|
| Position d'attaque | Position 4 à 20, impressions ≥ seuil | Optimiser la page qui se classe : title et H1 sur la requête, section manquante, FAQ, liens internes depuis les pages fortes |
| CTR anormal | Top 10 et CTR < moitié du repère | Réécrire title et description : bénéfice, chiffre, année si pertinent |
| Cannibalisation | Une requête servie par plusieurs pages (cliquer la requête dans la Search Console, onglet Pages) ou une page qui chute pendant qu'une autre monte sur le même sujet | Choisir une page cible, recentrer les autres sur une autre intention, liens internes vers la cible avec l'ancre exacte, fusion et redirection 301 si doublon |
| Cluster sans page | Impressions sur un thème sans page dédiée | Nouvelle page, format choisi d'après la SERP |
| Format inadapté | Le format dominant de la SERP n'est pas celui de notre page | Nouvelle page au bon format, intention distincte |
| Sujet en hausse | Trends en hausse ou concurrents positionnés, aucune page chez nous | Nouvelle page si le sujet sert une offre |
| Page en recul | Impressions en baisse de plus de 30 % ou perte de plus de 3 positions | Rafraîchir : faits datés, sections, liens, date de mise à jour réelle |
| Questions et prompts | Requêtes en question ou au format prompt | FAQ et paragraphes réponse dans la page qui se classe déjà |

Plus les corrections techniques (indexation, sitemap, liens cassés) et les actions GEO et hors site.

## 4. Prioriser

Score de chaque action = Impact × Confiance / Effort, chacun noté de 1 à 3 :
- Impact : impressions concernées, écart à la position 3, valeur business (la page sert-elle une offre payante ?)
- Confiance : force de la donnée (volume, cohérence SERP, concurrents)
- Effort : une balise (1), une section (2), une nouvelle page (3)

Garder pour une passe : toutes les corrections critiques, 5 à 10 optimisations, 3 à 5 nouvelles pages au plus. Relier chaque action à la donnée qui la justifie : c'est cette colonne qui rend le compte rendu crédible.

## 5. Les décisions qui demandent l'accord du client

Supprimer, fusionner ou rediriger une page ; changer l'URL d'une page qui a des positions ; modifier le title d'une page déjà dans le top 3 ; débloquer ou bloquer des robots ; toute soumission ou demande d'indexation. Les présenter avec la donnée et attendre la réponse.
