# Rédiger les nouveaux contenus et optimiser les pages (mode livraison)

## Travailler dans le gabarit du site

1. Travailler sur une copie extraite ; garder l'original intact pour le diff final.
2. Prendre comme gabarit l'article le plus récent du site. Découper : `<head>` (méta, JSON-LD), en-tête et navigation, corps, pied de page. Écrire un petit générateur (Python) qui réutilise l'en-tête et le pied à l'identique et produit le `<head>` et le corps de chaque nouvelle page. Ne pas redessiner : mêmes classes, mêmes blocs (« En bref », sommaire, encarts d'appel à l'action, FAQ, sources, cartes liées).
3. Garder les versions de CSS et de JavaScript ; n'incrémenter le numéro de version d'une feuille que si on la modifie, et seulement dans les pages qui en ont besoin.
4. Reprendre les auteurs existants (Person avec profil public en sameAs) et le schéma du site (Article, BreadcrumbList, FAQPage, HowTo pour un tutoriel).

## Plan type d'une nouvelle page

- Title : 50 à 60 caractères, requête principale au début, année si le sujet est daté (prix, plans).
- Meta description : 140 à 160 caractères, la réponse et un bénéfice.
- H1 : variante naturelle du title.
- Chapô, puis « En bref » : la réponse en 50 à 80 mots avec les chiffres clés. C'est le passage que les moteurs IA citent.
- Sections calquées sur les sous sujets de la SERP et les « Autres questions posées », titres formulés comme les requêtes réelles.
- Tableaux pour tout ce qui se compare (prix, plans, outils), étapes numérotées pour tout ce qui se fait.
- Un encart vers une offre du client au milieu, un appel à l'action à la fin.
- FAQ de 4 à 6 questions reprises mot pour mot des requêtes en question de la Search Console, chaque réponse autonome.
- Sources officielles en bas de page ; liens vers 3 pages internes au moins.
- Longueur : celle de la médiane du top 3 de la SERP, sans délayer (1 200 à 2 000 mots en général).

## Vérifier les faits

- Chaque prix, plan, date, fonctionnalité ou statistique est relevé pendant la session sur la source officielle (page tarifs, documentation, centre d'aide) et daté dans le texte (« relevé en décembre 2026 »).
- Aucun chiffre inventé, aucune citation de plus de 15 mots, aucune promesse de résultat.
- Signaler ce qui est extrapolé ou estimé.
- Relire les pages existantes qui citent les mêmes faits et corriger les incohérences (exemple : un prix qui a changé).

## Optimiser une page existante

- Title : commencer par la famille de requêtes qui a déjà des impressions ; ne pas supprimer les mots qui se classent ; ne pas toucher au title d'une page du top 3 sans accord.
- Ajouter la section manquante plutôt que réécrire la page ; ajouter la FAQ issue des questions Search Console.
- Mettre à jour `dateModified` et `article:modified_time` seulement pour un vrai changement.
- Garder l'URL. En cas de cannibalisation, recentrer la page secondaire sur une autre intention et la relier à la page cible avec l'ancre exacte.
- Ajouter des liens depuis les pages fortes (accueil, hub, pages qui ont le plus d'impressions) vers les pages à pousser.

## Fichiers transverses à mettre à jour

- Hub ou blog : cartes des nouvelles pages, compteurs de filtres, liste JSON-LD ItemList.
- Accueil : bloc des derniers articles.
- sitemap.xml : nouvelles URL et `lastmod` des pages modifiées.
- Redirections : `.html` vers l'URL propre pour chaque nouvelle page (Netlify `_redirects`).
- llms.txt : une ligne par nouvelle page, descriptions des pages modifiées.
- robots.txt : seulement sur décision du client.
- Images de partage : `scripts/og_image.py`, au style des images existantes (en ouvrir une d'abord) ; couvertures du hub au style existant.
- Flux RSS si absent et si le client est d'accord.

## Contrôler avant de livrer

1. `python3 scripts/site_audit.py <dossier> --md audit-final.md --json audit-final.json` (avec `--forbid-dashes` si le client proscrit les tirets) jusqu'à zéro critique et aucune alerte nouvelle.
2. `python3 scripts/screenshots.py --site <dossier> --pages "/ressources/nouvelle-page.html#faq" "/ressources/"` : regarder les captures bureau et mobile, corriger tout débordement.
3. Relire chaque nouvelle page en entier, comme un lecteur, et vérifier les liens sortants.
