---
name: audit-seo-geo
description: Audit SEO et GEO complet d'un site, mené comme une agence. Commence par un accueil qui demande le site, le livrable voulu, les accès, la marque et les concurrents, puis lit la Google Search Console et Bing Webmaster dans le navigateur, les tendances, les SERP et les concurrents, mesure la présence dans les réponses des IA, contrôle les fichiers du site par script, chiffre impressions et clics, priorise et propose les soumissions d'indexation (IndexNow, Bing, Search Console) avant tout envoi. Livre un compte rendu HTML chiffré, et le site corrigé quand ses fichiers sont fournis. À utiliser pour un audit SEO ou GEO, une passe SEO, un compte rendu SEO mensuel, mieux se classer sur Google, être cité par ChatGPT, Gemini ou Perplexity, et en anglais (SEO audit, GEO audit, technical SEO review, site health check, rank higher on Google, get cited in AI answers). Créé par Sequalo.
---

# Audit SEO et GEO processé

Mener un audit comme une agence : partir des données, décider avec elles, livrer un résultat vérifié et un compte rendu chiffré. Les fichiers `references/` détaillent chaque phase et les scripts de `scripts/` font les calculs. Les scripts sont dans le dossier de ce skill (chemin indiqué au chargement) ; les copier dans l'espace de travail si besoin. Ils n'utilisent que Python standard, sauf `og_image.py` (Pillow, numpy) et `screenshots.py` (Playwright), qui sont facultatifs.

## Deux modes, décidés au départ

- **Mode livraison** : l'utilisateur a fourni les fichiers du site (zip, dossier, dépôt de code). L'audit se termine par le site corrigé et enrichi, plus le compte rendu.
- **Mode compte rendu** : pas de fichiers, ou un site géré par un CMS (WordPress, Webflow, Shopify, Wix). L'audit se fait sur le site en ligne et se termine par le compte rendu et un plan d'action prêt à appliquer dans le CMS.

Annoncer le mode en une phrase au début. Un site construit avec un framework (Next.js, Astro, Hugo…) se modifie dans les sources, pas dans le HTML généré : livrer alors le dépôt modifié.

## Règles permanentes

- Aucune recommandation sans la donnée qui la justifie. Consigner chaque chiffre relevé, avec sa source et sa date, dans `donnees/releves.md`.
- Contrôler les totaux : les chiffres calculés doivent retomber sur les cartes de la Search Console avant toute conclusion. Une erreur repérée dans une passe précédente se corrige et se signale.
- Une page par intention. Repérer la cannibalisation avant de créer une page.
- Vérifier chaque fait daté (prix, plans, fonctionnalités) sur la source officielle pendant la session, et le dater dans le texte.
- Le navigateur sert à lire. Toute action qui change quelque chose (demande d'indexation, soumission de sitemap ou d'URL, ping IndexNow, téléchargement d'un export, requêtes envoyées depuis les comptes de l'utilisateur) se fait après un accord explicite, liste exacte à l'appui. Ne jamais saisir d'identifiants : demander à l'utilisateur de se connecter. Ne jamais résoudre un CAPTCHA.
- Pas de manipulation : texte caché, consignes aux IA dans les pages, faux avis, contenu différent pour les robots. Refuser en une phrase.
- Respecter les règles de rédaction du client (registre, auteurs, mots ou signes proscrits) et écrire dans la langue du site.
- Travailler sur une copie, garder l'original pour le diff.

## Phase 0 : accueil et cadrage

Avant toute collecte, réunir les informations du site. Lire `references/00-fiche-contexte.md` : il contient les questions d'accueil et le modèle de fiche.

1. Chercher d'abord une fiche contexte existante : documents du projet (chercher « contexte SEO » ou le domaine), fichier `contexte-site.md` à côté des fichiers du site, mémoire, notes de l'utilisateur. Lire aussi l'historique s'il existe : journal ou document de suivi SEO, passes précédentes, KPI, actions en attente. Si la fiche date de moins de 3 mois, la résumer en une ligne, demander s'il y a du nouveau et passer à la suite.
2. Sinon, déduire tout ce qui peut l'être (message de l'utilisateur, fichiers joints, site en ligne : CMS, langue, offres, marque), puis poser les questions d'accueil restantes en un seul formulaire (outil de questions à choix s'il existe, sinon un message court et numéroté). Ne jamais redemander ce qui est déjà connu. Vouvoyer par défaut, tutoyer si l'utilisateur tutoie.
3. Annoncer le mode qui en découle (livraison ou compte rendu) et le plan des phases en deux lignes.
4. Remplir la fiche contexte et proposer de l'enregistrer pour les passes suivantes. Ne jamais y écrire de mot de passe ni de clé API privée.
5. Vérifier les accès : outils de navigateur disponibles (Claude in Chrome de préférence, sinon le navigateur intégré), propriété Search Console, Bing Webmaster. Sans navigateur, demander l'export Search Console (requêtes, pages, dates, 3 mois, en mode Comparer) et continuer avec les fichiers et la recherche web.
6. Créer la liste de tâches : collecte, audit technique, diagnostic, plan, exécution (mode livraison), contrôle, livraison, indexation.

Si l'utilisateur ne répond pas (tâche planifiée ou absence), prendre la lecture la plus raisonnable, l'écrire en tête du compte rendu et continuer sans les actions qui demandent un accord.

## Phase 1 : collecter (navigateur)

Lire `references/01-search-console-bing.md` puis `references/02-serp-concurrents-tendances.md`.
1. Search Console, Performances : requêtes et pages sur 28 jours comparés aux 28 précédents, série quotidienne sur 90 jours, pays et appareils. Export CSV si l'utilisateur l'accepte (au delà de 150 lignes), sinon `scripts/gsc_extract.js` lu par parties.
2. Search Console, indexation : pages non indexées et raisons, sitemaps, inspection des pages clés, liens, Core Web Vitals, rapport IA générative s'il existe.
3. Bing Webmaster : performances, AI Performance, Site Explorer, sitemaps, IndexNow, volumes de mots clés.
4. Google Trends : 5 termes tête, 90 jours et 12 mois.
5. SERP des 5 à 10 clusters prioritaires (BLOC 1 de `scripts/browser_snippets.js`) : format dominant, domaines en tête, questions posées, aperçu IA.
6. Concurrents : plan des 3 premières pages des clusters clés (BLOC 2), inventaire par leur sitemap, contenus qu'ils ont et que le site n'a pas.
7. GEO : panel de 10 à 12 requêtes sur AI Mode, Gemini, ChatGPT, Perplexity, Copilot, après accord (`references/03-geo.md`).
8. Performance : PageSpeed Insights mobile pour l'accueil et les 3 pages les plus vues.

## Phase 2 : auditer le site

- Mode livraison : `python3 scripts/site_audit.py <zip|dossier> --md donnees/audit.md --json donnees/audit.json` (ajouter `--forbid-dashes` si le client proscrit les tirets de ponctuation). Le script trouve seul le sitemap, index compris.
- Mode compte rendu : BLOC 3 de `browser_snippets.js` sur le site en ligne (il trouve le sitemap par le robots.txt ou les noms courants et suit les index de sitemaps des CMS), BLOC 4 pour les redirections de domaine.
- Compléter avec `references/04-checklist-technique.md` (rendu sans JavaScript, 404, versions du domaine, vitesse, données structurées validées).

## Phase 3 : diagnostiquer et chiffrer

Lire `references/05-diagnostic-priorisation.md`.
1. Écrire `donnees/clusters.json` (une regex par intention, marque en premier, « Autres » en dernier).
2. `python3 scripts/gsc_analyze.py … --brand "<marque>" --clusters donnees/clusters.json --deploys "2026-11-05:Refonte des pages,2026-12-01:Nouveaux guides" --out donnees/stats`.
3. Contrôler les totaux, puis lire : évolution, tendance, effet des mises en ligne, marque et hors marque, part anonymisée, tranches de position, CTR face au repère, concentration, nouvelles pages, requêtes nouvelles et perdues, clusters, gisement de clics.
4. Classer chaque opportunité dans l'une des huit situations (position d'attaque, CTR anormal, cannibalisation, cluster sans page, format inadapté, sujet en hausse, page en recul, questions et prompts) et lui associer son action.
5. Prioriser par Impact × Confiance / Effort. Garder pour la passe : toutes les corrections critiques, 5 à 10 optimisations, 3 à 5 nouvelles pages au plus.

## Phase 4 : présenter le plan

Dans la réponse, en quelques lignes : les 3 constats chiffrés qui comptent, le plan (nouvelles pages, pages à optimiser, corrections, actions GEO, actions hors site). En mode livraison, enchaîner sans attendre, sauf pour les décisions qui demandent l'accord du client (suppression, fusion ou redirection de page, changement d'URL, title d'une page du top 3, robots).

## Phase 5 : exécuter (mode livraison)

Lire `references/06-redaction-optimisation.md`.
- Générer les nouvelles pages dans le gabarit du site, faits vérifiés, réponse en tête, tableaux, FAQ issue des questions Search Console, auteurs et schémas du site, liens internes entrants et sortants.
- Optimiser les pages existantes (title, sections, FAQ, dates de mise à jour réelles, liens depuis les pages fortes).
- Mettre à jour les fichiers transverses : index des articles, accueil, sitemap, redirections, llms.txt, images de partage (`scripts/og_image.py`).
- Contrôler : `site_audit.py` jusqu'à zéro critique, captures bureau et mobile (`scripts/screenshots.py`), relecture complète.
- Empaqueter le site (`references/08-livraison-compte-rendu.md`).

En mode compte rendu, rédiger les mêmes contenus et corrections sous forme de fiches prêtes à coller dans le CMS (title, description, sections, FAQ, données structurées).

## Phase 6 : livrer

1. Rédiger `spec.json` (synthèse, priorités, SERP, concurrents, GEO, actions avec la donnée qui les justifie, indexation, mesure, sources) et générer le compte rendu : `python3 scripts/report_html.py --stats donnees/stats/stats.json --audit donnees/audit.json --spec spec.json --out rapport-seo-<domaine>-<date>.html`. Ouvrir le rapport ou en faire une capture pour vérifier la mise en page. Le pied de page porte une mention discrète de la méthode ; ajouter `--sans-mention` si l'utilisateur ne la veut pas.
2. Mode livraison : envoyer le site à jour et le rapport. Mode compte rendu : envoyer le rapport et les fiches CMS.
3. Dans la réponse : constats chiffrés, ce qui a changé, risques, décisions en attente.
4. Indexation : lire `references/07-indexation-soumissions.md`. Calculer la liste des URL touchées (`scripts/indexnow_submit.py --diff ancien nouveau`, ou `--sitemap … --since …`), puis proposer en une question : IndexNow pour toutes les URL, demande d'indexation Search Console pour les nouvelles pages prioritaires, resoumission du sitemap, envoi d'URL Bing en option, automatisation d'IndexNow au déploiement si le site publie souvent. Agir seulement après le oui, et une fois les pages en ligne.
5. Consigner la passe dans le journal du projet s'il existe et proposer la date du prochain point de mesure.

## Ce qu'un expert ajoute toujours

- Le clic hors marque comme indicateur principal, la position moyenne seulement en appui.
- La date de chaque mise en ligne, pour lire l'effet des changements.
- La SERP avant la rédaction : le format qui gagne compte plus que l'avis.
- Une seule page cible par intention, et des liens internes qui le disent.
- Les limites des données dites clairement : anonymisation, personnalisation, faible volume, décalage de 2 à 3 jours.
- Un journal par passe : données, décisions, URL soumises, cibles chiffrées.

## Fichiers du skill

| Fichier | Rôle |
|---|---|
| `references/00-fiche-contexte.md` | Questions d'accueil et modèle de fiche contexte |
| `references/01-search-console-bing.md` | Adresses, export, extraction, pièges, rapports à lire |
| `references/02-serp-concurrents-tendances.md` | Trends, lecture des SERP, analyse concurrentielle |
| `references/03-geo.md` | Robots IA, entités, contenu citable, panel de citations |
| `references/04-checklist-technique.md` | Points techniques, contrôle du site en ligne, notation |
| `references/05-diagnostic-priorisation.md` | Statistiques, huit situations, priorisation |
| `references/06-redaction-optimisation.md` | Gabarit, plan de page, faits, fichiers transverses, contrôles |
| `references/07-indexation-soumissions.md` | IndexNow, Bing, Search Console, automatisation, procédure |
| `references/08-livraison-compte-rendu.md` | Livraison, format du compte rendu, spec.json, mesure, journal |
| `scripts/site_audit.py` | Audit technique et GEO des fichiers du site |
| `scripts/gsc_extract.js` | Extraction des tableaux Search Console dans la page |
| `scripts/browser_snippets.js` | SERP, plan d'une page concurrente, contrôle du site en ligne, redirections |
| `scripts/gsc_analyze.py` | Statistiques Search Console (export ou CSV) |
| `scripts/report_html.py` | Compte rendu HTML au format agence, imprimable |
| `scripts/indexnow_submit.py` | URL touchées entre deux versions, IndexNow, API Bing |
| `scripts/og_image.py` | Images de partage au style du site (facultatif) |
| `scripts/screenshots.py` | Captures de contrôle bureau et mobile (facultatif) |
