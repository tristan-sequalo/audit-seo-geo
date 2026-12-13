# Faire indexer les pages nouvelles et modifiées

Toutes les soumissions sont des actions faites au nom du client : présenter la liste exacte des URL et des systèmes, obtenir un oui explicite, puis agir. Ne rien soumettre avant que les pages soient en ligne (statut 200, canonique correcte, pas de noindex).

## Les systèmes, ce qu'ils valent, quand les proposer

| Système | Moteurs servis | Ce que ça fait | Comment | Limites |
|---|---|---|---|---|
| IndexNow | Bing, Yandex, Seznam, Naver, Yep (un envoi est partagé entre participants) | Signale qu'une URL est nouvelle, modifiée ou supprimée ; exploration en minutes ou heures | `scripts/indexnow_submit.py`, ou adresses GET dans le navigateur | Google n'y participe pas ; c'est un signal, pas une garantie d'indexation ; 10 000 URL par envoi |
| Bing Webmaster, envoi d'URL | Bing (donc Copilot et moteurs partenaires) | Mise en file prioritaire des URL | Interface « Envoi d'URL », ou API SubmitUrlBatch avec la clé API du compte (`--bing-api-key`) | Quota quotidien affiché dans l'outil ; doublon d'IndexNow, utile en complément ou si IndexNow répond 202 longtemps |
| Search Console, demande d'indexation | Google | Ajoute l'URL à la file d'exploration prioritaire | Inspection de l'URL, bouton « Demander l'indexation », une URL à la fois | Quota quotidien limité (de l'ordre d'une dizaine par propriété, non documenté) ; réserver aux pages les plus importantes |
| Search Console, sitemap | Google | Relecture du sitemap et découverte des URL ; lastmod exact aide à prioriser les recrawls | Rapport Sitemaps : soumettre ou resoumettre `sitemap.xml` | Le ping de sitemap anonyme de Google ne fonctionne plus (erreur 404 depuis fin 2023) : ne pas l'utiliser |
| Bing Webmaster, sitemap | Bing | Relecture du sitemap | Rubrique Sitemaps | La soumission anonyme par ping n'est plus prise en charge non plus |
| API d'inspection d'URL (Search Console) | Google | Lecture seule : statut d'indexation par URL, à grande échelle | API avec authentification OAuth | Ne demande pas l'indexation ; utile pour suivre des centaines d'URL |
| API Indexing de Google | Google | Réservée aux pages d'offres d'emploi (JobPosting) et de diffusion en direct (BroadcastEvent) | API avec compte de service | Ne jamais l'utiliser pour des articles ou des pages d'offres : contraire aux règles de Google |
| Liens internes depuis l'accueil et le hub | Tous | Accélère la découverte par tous les robots | Bloc « derniers articles », cartes du hub, liens contextuels | Le levier le plus fiable pour Google, à faire dans la version livrée |
| Flux RSS ou Atom | Google, Bing, agrégateurs | Signale les nouveautés à chaque mise à jour du flux | Fichier `feed.xml` déclaré dans le `<head>` de l'accueil | À générer avec le site |
| Automatisation au déploiement | Moteurs IndexNow | Envoi automatique des URL changées à chaque mise en ligne | Netlify : extension de build ou fonction déclenchée au déploiement qui appelle IndexNow ; GitHub Actions après publication ; Cloudflare : Crawler Hints ; plusieurs CMS l'intègrent (Shopify, Wix, Duda, extensions WordPress) | À proposer quand le client publie souvent |

## Procédure après chaque mise en ligne

1. Vérifier en ligne les URL nouvelles et modifiées : statut 200, canonique auto référente, pas de noindex (BLOC 3 de `browser_snippets.js`, ou ouverture de chaque page).
2. Calculer la liste des URL touchées entre deux versions du site :
   `python3 scripts/indexnow_submit.py --diff ancienne-version.zip nouvelle-version/`
   (pages nouvelles et modifiées, URL lues dans les canoniques, pages noindex écartées). Variante : `--sitemap https://domaine/sitemap.xml --since AAAA-MM-JJ`.
3. Proposer à l'utilisateur, en une seule question qui liste les URL : IndexNow pour toutes, demande d'indexation Google pour les nouvelles pages prioritaires (5 au plus), resoumission du sitemap si le nombre d'URL a changé, envoi d'URL Bing en option. Proposer aussi, si le site publie souvent, d'automatiser IndexNow au déploiement.
4. Après accord :
   - IndexNow : `python3 scripts/indexnow_submit.py --diff … --send`. Si le réseau de l'espace de travail bloque l'API, lancer la même commande sur l'ordinateur de l'utilisateur (shell de l'appareil, si disponible), ou ouvrir dans Chrome chaque adresse GET affichée en mode simulation. Réponse attendue 200 ou 202 ; 403 signifie que le fichier de clé n'est pas en ligne.
   - Search Console : inspection de l'URL, puis « Demander l'indexation », une URL à la fois, dans l'ordre de priorité.
   - Sitemap : rapport Sitemaps, resoumettre, vérifier la date de lecture et le nombre d'URL découvertes.
   - Bing : rubrique Envoi d'URL, coller la liste ; ou `--bing-api-key` si l'utilisateur fournit sa clé (ne jamais la recopier dans un fichier ni dans le compte rendu).
5. Consigner dans le compte rendu (section Indexation) : système, URL, date, réponse.
6. Contrôler à J+3 et J+7 : inspection d'URL Google (indexée ou non), Site Explorer et inspection Bing, `site:domaine.com/chemin` sur bing.com.

## Créer une clé IndexNow si le site n'en a pas

Générer une chaîne hexadécimale de 32 caractères, déposer à la racine un fichier `<clé>.txt` qui contient exactement la clé, l'inclure dans le zip livré, et l'utiliser après la mise en ligne. `site_audit.py` et `indexnow_submit.py` détectent la clé automatiquement.
