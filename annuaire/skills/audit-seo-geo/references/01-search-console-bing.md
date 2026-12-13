# Collecte Search Console et Bing Webmaster dans le navigateur

Lire en entier avant la phase de collecte. Toutes les actions ici sont des lectures, sauf mention contraire.

## Préparer le navigateur

1. Utiliser le navigateur disponible : Claude in Chrome de préférence (il porte les connexions de l'utilisateur), sinon le navigateur intégré. Si les outils sont à charger (par exemple via ToolSearch), les charger tous en un seul appel : contexte des onglets, création d'onglet, navigation, clic et capture, recherche d'élément, texte de la page, exécution de JavaScript, actions groupées, fermeture d'onglet.
2. Lire le contexte des onglets, puis travailler dans un onglet neuf. Fermer l'onglet à la fin.
3. Grouper les actions prévisibles en un seul appel quand l'outil le permet (navigation, attente, extraction).
4. Si une page demande une connexion : s'arrêter et demander à l'utilisateur de se connecter. Ne jamais saisir d'identifiants.
5. Les sorties de l'exécution de JavaScript sont tronquées vers 1 000 caractères (plus tôt dans un lot) : tout ce qui est long passe par une variable de la page, lue en parties de 850 caractères.

## Trouver la propriété

- Choisir la propriété (domaine ou préfixe d'URL) dans le sélecteur en haut à gauche de la Search Console ; en cas de doute, lire la liste des propriétés dans le texte de la page.

## Rapport Performances : les réglages

Dans Performances, Résultats de recherche :
- cocher les quatre métriques (clics, impressions, CTR, position) ;
- période : onglet Comparer, « Comparer les 28 derniers jours à la période précédente » ;
- lire les onglets Requêtes, Pages, Pays, Appareils et Apparence ;
- série quotidienne : période de 3 mois, sans comparaison, onglet Dates ;
- rapport IA générative, s'il existe : même menu, mêmes réglages.

Pièges vérifiés :
- Les quatre métriques doivent être cochées, sinon CTR et position manquent dans le tableau.
- En mode Comparer, l'onglet Jours n'a pas de tableau : prendre la série quotidienne en 3 mois sans comparaison et découper soi même les périodes.
- Toujours régler les dates par le sélecteur : bouton des périodes, onglet Comparer, « Comparer les 28 derniers jours à la période précédente », Appliquer.
- Les données ont 2 à 3 jours de décalage : noter la date de « Dernière mise à jour ».

## Méthode A, recommandée au delà de 150 lignes : l'export

Bouton « Exporter » en haut à droite, puis le format CSV. L'export contient en un fichier zip tous les onglets (requêtes, pages, pays, appareils, apparence, graphique quotidien), jusqu'à 1 000 lignes chacun, avec les deux périodes en mode Comparer.
- L'export crée un fichier sur l'ordinateur : demander l'accord de l'utilisateur en précisant le fichier et sa source.
- Le fichier arrive dans le dossier de réception habituel de l'utilisateur. S'il est connecté à la session, le lire avec les outils de fichiers de l'appareil (lister le dossier, puis copier le fichier dans l'espace de travail). Sinon, demander de le joindre.
- Analyse : lire les fichiers de l'export et calculer les indicateurs de `references/05-diagnostic-priorisation.md`.

## Méthode B, sans fichier : extraction dans la page

1. Ouvrir l'onglet voulu, régler « Lignes par page » sur 500 : chercher l'élément « Nombre de lignes par page », cliquer, puis l'option « 500 ».
2. Lire le tableau dans la page : par le texte de la page, ou avec un court code JavaScript écrit dans la session qui parcourt les lignes du tableau et renvoie dimension, clics, impressions, CTR, position (et valeurs précédentes en mode Comparer) par blocs de moins de 900 caractères, car les sorties longues sont tronquées.
3. Lire les blocs dans l'ordre, plusieurs par appel groupé.
4. Concaténer les parties dans l'ordre, sans les lignes « PART i/n », dans un fichier local (`donnees/requetes-28j.csv`, `donnees/pages-28j.csv`, `donnees/jours-90j.csv`). Les requêtes très longues (prompts d'agents IA) sont coupées à 160 caractères : deux lignes peuvent alors porter le même libellé, garder les deux.
5. Relever aussi les totaux des cartes (clics, impressions, CTR, position, période et précédente) : ils figurent dans le texte de la page (texte de la page, premières lignes) et servent de contrôle.

Contrôle obligatoire : les totaux calculés à partir de la série quotidienne doivent retomber sur les cartes de la Search Console (à quelques unités près). Sinon, chercher l'erreur avant d'écrire une seule conclusion. Exemple vécu : un premier relevé a pris une période de 3 mois pour 28 jours parce que le paramètre de dates avait été ignoré.

## Les autres rapports Search Console à lire

| Rapport | Où | Ce qu'on note |
|---|---|---|
| Pages (indexation) | menu de gauche, Pages | Indexées, non indexées, chaque raison et 2 ou 3 URL d'exemple par raison |
| Sitemaps | menu de gauche, Sitemaps | Date de dernière lecture, nombre d'URL découvertes, écart avec le sitemap réel |
| Inspection d'URL | barre « Inspecter n'importe quelle URL » | Pour les pages clés et les nouvelles pages : indexée ou non, dernière exploration, canonique retenue par Google |
| Liens | menu de gauche, Liens | Pages les plus liées de l'extérieur, sites référents, liens internes par page |
| Core Web Vitals | menu de gauche, Signaux Web essentiels | URL lentes ou instables, mobile d'abord |
| Améliorations | menu de gauche (fil d'Ariane, etc.) | Erreurs de données structurées |

La demande d'indexation (bouton dans l'inspection) est une action : voir `07-indexation-soumissions.md`.

## Bing Webmaster Tools

Ouvrir Bing Webmaster Tools, choisir le site, puis le menu de gauche.

| Rubrique | Ce qu'on note |
|---|---|
| Performances de recherche | Clics, impressions, requêtes, pages, sur 3 mois |
| AI Performance | Citations du site dans Copilot et chez les partenaires de Bing (indicateur GEO) |
| Inspection d'URL | « Discovered but not crawled », date de dernière exploration, problèmes SEO détectés |
| Site Explorer | Pages explorées et dates : preuve que Bingbot revient |
| Sitemaps | Dernière lecture et nombre d'URL |
| IndexNow | Envois reçus, erreurs de clé |
| Backlinks | Domaines référents (souvent zéro sur un site jeune) |
| Recherche de mots clés | Volumes de recherche Bing France pour 10 à 20 mots candidats, tendance sur la période |

## Ce qui sort de cette phase

Un dossier `donnees/` avec les CSV, un fichier `donnees/releves.md` qui consigne chaque chiffre relevé avec sa source et sa date, et la liste des pages non indexées avec leur raison.
