# Audit SEO et GEO pour Claude

Skill Claude gratuit, créé par [Sequalo](https://sequalo.com/?utm_source=audit-seo-geo&utm_medium=github).

Un audit SEO et GEO complet, mené comme une agence, directement dans Claude. Le skill commence par quelques questions sur votre site, lit vos données Google Search Console et Bing Webmaster dans votre navigateur, analyse les résultats de recherche, vos concurrents et votre présence dans les réponses des IA (ChatGPT, Gemini, Perplexity, Copilot, AI Mode), contrôle les fichiers du site, puis livre un compte rendu chiffré et un plan d'action priorisé.

![Début d'un compte rendu produit par le skill, sur un site et des données fictifs](exemple/apercu-rapport.png)

Exemple complet, sur un site et des données fictifs : [exemple/rapport-demo-atelier-arbelle.html](exemple/rapport-demo-atelier-arbelle.html) (à télécharger puis ouvrir dans un navigateur).

## Ce que vous obtenez

- Un compte rendu HTML imprimable, au format agence : évolution des clics et des impressions, statistiques de la série (tendance, effet des mises en ligne, semaine type), marque et hors marque, part des requêtes anonymisées, positions et taux de clic face à un repère, thématiques, pages, audit technique noté, SERP et concurrents, panel de citations dans les IA, plan d'action, indexation et indicateurs à suivre.
- Le site corrigé et enrichi quand vous fournissez ses fichiers (zip, dossier ou dépôt de code d'un site statique ou construit avec un framework).
- Pour un site WordPress, Webflow, Shopify ou Wix : des fiches prêtes à coller dans le CMS (title, description, sections, FAQ, données structurées).
- Les soumissions d'indexation préparées (IndexNow pour Bing, Yandex, Seznam, Naver et Yep, Search Console, Bing Webmaster), envoyées seulement après votre accord.

## Déroulé

1. Accueil : le site, le livrable voulu, les accès disponibles, la marque et les concurrents. Rien de ce qui se déduit du site n'est redemandé, et une fiche contexte est proposée pour les passes suivantes.
2. Collecte : Search Console, Bing Webmaster, Google Trends, SERP, concurrents, panel IA, PageSpeed.
3. Audit technique des fichiers ou du site en ligne (sitemap et index de sitemaps, robots.txt et robots IA, balises, maillage, données structurées, llms.txt).
4. Diagnostic chiffré et priorisation par impact, confiance et effort.
5. Exécution des corrections et des nouveaux contenus, si les fichiers sont fournis.
6. Livraison du compte rendu et proposition des soumissions d'indexation.

## Prérequis

- Claude avec la création et la modification de fichiers (exécution de code) activée dans les paramètres.
- Pour lire Search Console et Bing Webmaster : Claude in Chrome ou le navigateur intégré de l'application de bureau. Sans navigateur, le skill travaille à partir d'un export CSV de la Search Console.
- Les scripts n'utilisent que Python standard. Facultatif : Pillow et numpy pour les images de partage, Playwright pour les captures de contrôle.

## Installation

### Dans Claude (web, bureau)

1. Téléchargez [dist/audit-seo-geo.zip](dist/audit-seo-geo.zip).
2. Ouvrez la page Skills des réglages de Claude ([claude.ai/customize/skills](https://claude.ai/customize/skills)), cliquez sur +, créez un skill en choisissant l'import d'un fichier, puis sélectionnez le zip.
3. Le skill apparaît dans votre liste et se déclenche dès que vous demandez un audit SEO. Les skills ajoutés à votre compte se chargent aussi dans Claude Code.

### Dans Claude Code

```
/plugin marketplace add tristan-sequalo/audit-seo-geo
/plugin install audit-seo-geo@sequalo
```

## Exemples de demandes

- « Fais un audit SEO de monsite.fr »
- « Voici le zip de mon site : passe SEO complète et renvoie le site à jour »
- « Compte rendu SEO mensuel de monsite.fr, comparé au mois dernier »
- « Mon site est il cité par ChatGPT et Perplexity ? »

## Ce que le skill ne fait jamais sans votre accord

- Soumettre des URL, télécharger un export, interroger des IA avec vos comptes : la liste exacte vous est montrée avant chaque action.
- Il ne saisit jamais de mot de passe, ne résout pas de CAPTCHA et ne recopie jamais une clé API dans un fichier.
- Aucune technique manipulatrice : texte caché, consignes aux IA dans les pages, faux avis.

## Limites

- Interface de la Search Console en français ou en anglais.
- Site corrigé seulement pour les sites statiques et les dépôts de code ; pour un CMS, fiches à coller.
- Données Search Console décalées de 2 à 3 jours, requêtes anonymisées non détaillées par Google.

## Confidentialité

Le skill tourne dans votre session Claude. Aucune donnée n'est envoyée à Sequalo. Le compte rendu porte en pied de page une mention discrète du skill ; demandez un rapport sans mention pour la retirer.

## Licence

MIT, Sequalo SAS. Une version sans scripts, publiée dans l'annuaire de Claude, se trouve dans le dossier `annuaire/`.

## À propos de Sequalo

Sequalo automatise les tâches répétitives et intègre l'IA dans les process des entreprises (Claude, ChatGPT, n8n, Make). [sequalo.com](https://sequalo.com/?utm_source=audit-seo-geo&utm_medium=github)
