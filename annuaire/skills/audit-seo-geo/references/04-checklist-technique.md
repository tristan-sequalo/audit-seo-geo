# Checklist technique

Les points marqués (S) se vérifient sur les fichiers du site : lecture directe, ou un court code Python standard écrit dans la session pour un gros site. Le reste se contrôle à la main ou dans le navigateur.

## Indexation et exploration
- (S) robots.txt présent, pas de `Disallow: /` général, ligne Sitemap
- (S) sitemap.xml : toutes les pages indexables, aucune page noindex, redirigée ou absente, URL identiques aux canoniques, lastmod présent et exact
- (S) Canonique absolue en https, auto référente sur chaque page indexable
- (S) noindex réservé aux pages utilitaires (404, remerciements)
- (S) Pages orphelines, pages avec un seul lien entrant, liens internes cassés, liens vers des URL redirigées
- (S) Redirections .html vers l'URL propre si le site sert des URL sans extension (Netlify : fichier _redirects)
- Une seule version du domaine : http vers https et www vers sans www (ou l'inverse) en 301. vérification manuelle
- La page 404 renvoie bien le statut 404 (ouvrir une adresse inexistante)
- Profondeur : toute page importante à 3 clics au plus de l'accueil
- Anciens sous domaines ou doublons (exemple : un sous domaine de prévisualisation) redirigés ou en noindex
- Hreflang si le site existe en plusieurs langues

## Contrôle du site en ligne sans les fichiers
Ouvrir une page du site dans Chrome et contrôler chaque URL du sitemap (trouvé par le robots.txt, index de sitemaps suivis, échantillon réparti au delà de 150 URL) : statut, redirection, title, description, canonique, robots, H1 et JSON-LD de chaque URL du sitemap, plus robots.txt, llms.txt et une adresse inexistante. Lire `window.__x.part(0)`… et ranger le tout dans `donnees/site-en-ligne.csv`.

## Balises et contenu
- (S) Title présent, unique, 30 à 60 caractères, requête principale au début
- (S) Meta description présente, unique, 70 à 160 caractères, qui donne envie de cliquer
- (S) Un seul H1, hiérarchie des titres sans saut, pas de titre vide
- (S) Open Graph complet (title, description, image 1200 × 630 qui existe, url) et twitter:card
- (S) Attribut lang, meta viewport
- (S) Contenu mince : moins de 300 mots sur une page indexable non utilitaire
- (S) Aucun tiret de ponctuation si le client les proscrit
- Une intention par page, pas deux pages sur la même requête (voir la cannibalisation dans `05-diagnostic-priorisation.md`)

## Données structurées
- (S) JSON-LD valide, présent sur les pages indexables
- (S) Accueil : Organization ou équivalent avec sameAs, et WebSite
- (S) Article : author (Person avec sameAs de préférence), dateModified
- (S) FAQPage : autant de questions balisées que de questions visibles
- BreadcrumbList sur les pages profondes, Service pour les offres, HowTo pour les tutoriels
- Google ne montre plus les résultats enrichis FAQ et HowTo pour la plupart des sites : ces balisages restent utiles pour la compréhension par les machines, sans promettre d'affichage enrichi
- Valider un gabarit nouveau ou modifié avec le test des résultats enrichis (`https://search.google.com/test/rich-results?url=…`) et `https://validator.schema.org/`

## Médias
- (S) Images avec alt, width et height ; images introuvables ; images de plus de 300 Ko
- Formats modernes (WebP, AVIF) pour les images de contenu, chargement différé sous la ligne de flottaison

## Performance
- PageSpeed Insights en mobile pour l'accueil et les 3 pages qui ont le plus d'impressions : `https://pagespeed.web.dev/analysis?url=…&form_factor=mobile`, ou l'API sans clé ouverte dans Chrome puis lue dans le texte de la page : `https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=…&strategy=mobile`
- Cibles : LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1. Comparer aux données réelles du rapport Core Web Vitals
- Polices préchargées, ressources statiques en cache long (Netlify : fichier _headers), JavaScript limité sur les pages de contenu

## Découverte des nouvelles pages
- (S) Fichier de clé IndexNow à la racine
- (S) Flux RSS ou Atom déclaré sur l'accueil (aide Google et Bing à découvrir les nouveaux contenus)
- Nouvelles pages liées depuis l'accueil et le hub dès la mise en ligne

## Notation
Noter chaque catégorie sur 100 (critique moins 15, alerte moins 5, opportunité moins 1) et fait la moyenne. C'est un indicateur de suivi d'une passe à l'autre, pas une vérité absolue : le compte rendu le présente comme tel.
