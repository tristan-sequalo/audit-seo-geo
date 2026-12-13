# Audit SEO et GEO pour Claude

Skill Claude gratuit, créé par [Sequalo](https://sequalo.com/?utm_source=audit-seo-geo&utm_medium=annuaire).

Un audit SEO et GEO complet, mené comme une agence, directement dans Claude. Le skill commence par quelques questions sur votre site, lit vos données Google Search Console et Bing Webmaster dans votre navigateur, analyse les résultats de recherche, vos concurrents et votre présence dans les réponses des IA (ChatGPT, Gemini, Perplexity, Copilot, AI Mode), contrôle le site, puis livre un compte rendu chiffré et un plan d'action priorisé.

## Ce que vous obtenez

- Un compte rendu HTML imprimable au format agence : évolution des clics et impressions, marque et hors marque, positions et taux de clic, thématiques, audit technique, SERP et concurrents, citations dans les IA, plan d'action, indexation, indicateurs à suivre.
- Le site corrigé quand vous fournissez ses fichiers, ou des fiches prêtes à coller dans votre CMS.
- Les soumissions d'indexation préparées (IndexNow, Search Console, Bing Webmaster), envoyées seulement après votre accord.

## Mention de l'éditeur

Le compte rendu HTML porte en pied de page la ligne « Réalisé avec le skill audit-seo-geo de Sequalo », avec un lien vers sequalo.com. C'est la seule promotion ajoutée par le skill ; demandez un rapport sans mention pour la retirer.

## Utilisation

Demandez par exemple « Fais un audit SEO de monsite.fr » ou « Mon site est il cité par ChatGPT et Perplexity ? ». Le skill pose ses questions, puis déroule l'audit.

Prérequis : création et modification de fichiers activée dans les paramètres de Claude ; Claude in Chrome ou le navigateur intégré de l'application de bureau pour lire la Search Console (sinon, un export CSV suffit).

Cette version de l'annuaire ne contient pas de scripts : Claude fait les calculs lui même. La version complète, avec scripts prêts à l'emploi, est sur [github.com/tristan-sequalo/audit-seo-geo](https://github.com/tristan-sequalo/audit-seo-geo).

## Ce que le skill ne fait jamais sans votre accord

Soumettre des URL, télécharger un export, interroger des IA avec vos comptes. Il ne saisit jamais de mot de passe et n'utilise aucune technique manipulatrice.

## À propos de Sequalo

Sequalo automatise les tâches répétitives et intègre l'IA dans les process des entreprises. [sequalo.com](https://sequalo.com/?utm_source=audit-seo-geo&utm_medium=annuaire)

## Services externes et données

Le skill ne transmet rien à Sequalo. Avec l'accord explicite de l'utilisateur, à chaque fois, il peut :
- envoyer la liste des URL du site à IndexNow (api.indexnow.org), qui la partage avec Bing, Yandex, Seznam, Naver et Yep ;
- demander l'indexation d'URL dans Google Search Console et Bing Webmaster Tools, depuis le compte de l'utilisateur ;
- poser des questions types à ChatGPT, Gemini, Perplexity, Copilot et Google AI Mode pour mesurer la présence du site dans leurs réponses ;
- consulter Google, Bing, Google Trends et PageSpeed Insights, et lire les pages publiques des concurrents.

Les données lues (statistiques Search Console, pages du site) restent dans la session Claude de l'utilisateur.

Licence MIT, Sequalo SAS.
