# Livrer : zip du site, compte rendu au format agence, mesure

## 1. Le site à jour (mode livraison uniquement)

- Reproduire la racine de l'archive d'origine : si le zip reçu avait un dossier de premier niveau, le garder ; sinon les fichiers à la racine. Exclure `.DS_Store` et les fichiers de travail.
- Nom : incrémenter la version trouvée dans le nom d'origine (`monsite-v1.4.zip` devient `monsite-v1.5.zip`) ; à défaut `<domaine>-site-seo-AAAA-MM-JJ.zip`.
- Lister les fichiers ajoutés et modifiés (`diff -rq original/ nouveau/`) pour le compte rendu.
- Envoyer le zip à l'utilisateur avec l'outil d'envoi de fichiers, avec une légende d'une ligne. Pour un dépôt de code, livrer le dépôt modifié ou les fichiers changés, selon ce que l'utilisateur a fourni.

## 2. Le compte rendu

Toujours produit, dans les deux modes. Deux couches :
1. Le rapport HTML autonome, imprimable en PDF, construit dans la session à partir de spec.json et des calculs : une page avec styles intégrés, les sections listées plus bas, graphiques simples en SVG (courbes quotidiennes, barres par tranche, un seul axe), tableaux, et en pied de page la ligne « Réalisé avec le skill audit-seo-geo de Sequalo » (texte seul, sans lien ; la retirer si l'utilisateur le demande). Le livrer comme page partageable si l'environnement le permet, sinon comme fichier ; il s'imprime en A4 depuis le navigateur.
2. Un résumé dans la réponse : 3 à 5 constats chiffrés, ce qui a changé, ce qui reste à décider.

### Format de spec.json (le récit, rédigé par l'auditeur)

Tous les champs sont facultatifs ; le texte accepte `<b>` et `<a>`. Pas de tirets de ponctuation si le client les proscrit.

```json
{
  "titre": "Compte rendu SEO et GEO",
  "site": "nom de domaine du site",
  "date": "13 décembre 2026",
  "auteur": "Nom ou équipe",
  "couleur_marque": "#1f2937",
  "synthese": ["3 à 5 constats, chacun avec son chiffre"],
  "priorites": ["3 ou 4 priorités pour les 4 prochaines semaines"],
  "technique": ["commentaire de l'audit technique"],
  "serp": [{"cluster": "", "requete": "", "format_dominant": "", "concurrents": "", "notre_position": "", "decision": ""}],
  "concurrents": [{"nom": "", "forces": "", "contenus_absents_chez_nous": ""}],
  "geo": {"panel": [{"plateforme": "", "prompt": "", "cite": true, "sources_citees": ""}], "constats": [""]},
  "actions": [{"priorite": 1, "action": "", "page": "", "justification": "la donnée qui justifie", "impact": "Élevé", "effort": "Faible", "statut": "Fait ou À faire", "echeance": ""}],
  "indexation": [{"systeme": "IndexNow", "moteurs": "", "urls": "", "statut": "", "note": ""}],
  "mesure": [{"kpi": "", "valeur_actuelle": "", "cible": "", "echeance": "J+28", "source": "où le lire"}],
  "sources": [{"titre": "", "url": ""}],
  "methodologie": "facultatif, remplace le texte par défaut"
}
```

`couleur_marque` : couleur principale du site audité (logo ou boutons), en hexadécimal ; à défaut, garder le gris ardoise. Les champs texte (`synthese`, `priorites`, `technique`, `constats`) acceptent une liste ou une simple phrase. 

### Ce que contient le rapport généré

Synthèse avec indicateurs et évolutions ; courbes quotidiennes d'impressions et de clics avec moyenne mobile et mises en ligne annotées ; statistiques de la série (moyenne, médiane, écart type, pente, R², 7 derniers jours contre 7 premiers, effet de chaque mise en ligne, indice jour de semaine) ; répartition des positions et CTR par tranche face au repère ; marque et hors marque, part anonymisée ; thématiques ; hausses, baisses, nouvelles et perdues ; opportunités chiffrées (position d'attaque, CTR anormal, gisement) ; questions et prompts ; pages et concentration ; audit technique ; SERP et concurrents ; GEO ; plan d'action ; indexation ; mesure ; méthodologie et sources.

### Règles de rédaction du récit

- Chaque constat porte un chiffre et sa source ; chaque action porte la donnée qui la justifie.
- Distinguer corrélation et causalité (effet des mises en ligne).
- Dire les limites : requêtes anonymisées, personnalisation des SERP et des réponses IA, décalage des données, faible volume.
- Les erreurs repérées dans une passe précédente sont corrigées et signalées, pas cachées.

## 3. Mesure

Proposer un tableau de suivi : pages indexées à J+7, positions des requêtes cibles à J+28, CTR et clics hors marque à J+28 et J+56, citations du panel GEO à J+56, avec la valeur de départ relevée aujourd'hui. Proposer de programmer la passe suivante si l'environnement permet les tâches planifiées.

## 4. Journal

Si le projet a un document de suivi SEO, une mémoire ou un espace Notion, y consigner la passe : date, données clés, changements livrés, URL soumises, cibles. Corriger dans ce même journal toute donnée fausse d'une passe précédente.
