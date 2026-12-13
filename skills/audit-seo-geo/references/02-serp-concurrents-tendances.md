# Tendances, SERP et concurrents

## Google Trends

Adresse de comparaison (5 termes au plus, pays et période) :
`https://trends.google.fr/trends/explore?date=today%203-m&geo=FR&q=terme1,terme2,terme3&hl=fr`
(12 mois : `date=today%2012-m`).

- Choisir 5 termes tête du marché, issus des clusters de la Search Console et des offres du client.
- Lire les moyennes sur une capture d'écran (les barres « Moyenne » à gauche du graphique). La lecture du texte de la page ne donne la série chiffrée que pour un terme seul.
- Les « requêtes associées » sont souvent polluées par des homonymes ou du bruit (exemple : « claude » renvoie vers des personnes, « claude code » vers des requêtes sans rapport). Ne les citer que si elles ont un sens métier. Pour un mot ambigu, saisir le terme dans le champ et choisir la suggestion « Sujet » plutôt que la chaîne.
- Trends donne des volumes relatifs. Pour des volumes absolus : Recherche de mots clés de Bing Webmaster, ou Keyword Planner si l'utilisateur a un compte Google Ads, ou les impressions Search Console comme ordre de grandeur.

## Lire une SERP

Pour chaque cluster prioritaire (5 à 10), ouvrir
`https://www.google.fr/search?q=REQUETE&hl=fr&gl=fr&pws=0&num=10`
puis exécuter le BLOC 1 de `scripts/browser_snippets.js` (top organique, questions « Autres questions posées », présence d'un aperçu IA).

- Bandeau de consentement : choisir l'option la plus protectrice (« Tout refuser »).
- Page « trafic inhabituel » ou CAPTCHA : s'arrêter, ne pas le résoudre, passer par l'outil de recherche web pour cette requête et le signaler.
- Le résultat reste influencé par le compte et le lieu : le dire dans le compte rendu.

Pour chaque SERP, noter dans un tableau : requête, format dominant (liste « meilleurs », guide, comparatif, page prix, page outil, annuaire, vidéo, forum, page officielle), intention (information, comparaison, achat, marque), domaines du top 5, aperçu IA oui ou non, questions posées, notre position (Search Console), décision.

Règle de décision : si notre page a déjà le format dominant, on l'optimise ; sinon on crée une page au format qui gagne, avec une intention distincte de la page existante pour éviter la cannibalisation.

## Analyser un concurrent

1. Repérer les domaines qui reviennent dans plusieurs SERP : ce sont les vrais concurrents de contenu, pas forcément les concurrents commerciaux.
2. Ouvrir les 3 premières pages des clusters clés et exécuter le BLOC 2 de `scripts/browser_snippets.js` : titre, volume de texte, types JSON-LD, dates, plan H1 à H3, tableaux, FAQ.
3. Lire le sitemap du concurrent (celui indiqué dans son robots.txt, sinon `https://domaine/sitemap.xml` ; suivre l'index de sitemaps des CMS, avec la lecture du texte de la page ou l'outil de lecture web) pour inventorier ses contenus. Regrouper les adresses par thème et lister les thèmes qu'il couvre et que le site audité ne couvre pas, pondérés par les impressions Search Console et par Trends.
4. Rester raisonnable : quelques pages par concurrent, lecture humaine, pas d'aspiration de site.

## Ce qui sort de cette phase

Un tableau SERP (une ligne par cluster), un tableau concurrents (forces, contenus que nous n'avons pas), et la liste des sujets en hausse (Trends) sans page dédiée chez le client.
