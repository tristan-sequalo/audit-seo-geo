# Accueil : les questions du départ et la fiche contexte

## Règle

Déduire avant de demander. Tout ce qui se lit dans le message, les fichiers joints, le site en ligne (CMS, langue, offres, marque, auteurs, clé IndexNow, robots.txt) ou une fiche existante ne se demande pas. Poser le reste en un seul formulaire, deux au maximum. Avec un outil de questions à choix (4 questions par appel au plus), utiliser les formulaires ci dessous ; sinon, envoyer les mêmes questions dans un message court et numéroté.

## Formulaire 1 (toujours, sauf ce qui est déjà connu)

| # | Question | Type | Choix |
|---|---|---|---|
| 1 | Quel site auditer (domaine), et quelles offres ou pages comptent le plus pour vous ? | texte libre | |
| 2 | Que voulez vous à la fin de l'audit ? | choix unique | Compte rendu seul · Compte rendu et site corrigé (fichiers fournis) · Compte rendu et fiches à coller dans mon CMS |
| 3 | À quoi puis je accéder dans votre navigateur ? | choix multiples | Search Console du site · Bing Webmaster Tools · Chrome connecté à Claude · Rien de tout ça, je fournirai un export |
| 4 | Votre marque et ses variantes, vos 3 principaux concurrents, le pays et la langue visés ? | texte libre | |

Si l'utilisateur choisit « site corrigé » sans avoir joint les fichiers, lui demander le zip, le dossier ou le dépôt avant la phase 2. Formulations à adapter au registre de l'utilisateur (vouvoiement par défaut).

## Formulaire 2 (seulement si utile)

| # | Question | Quand la poser | Type | Choix |
|---|---|---|---|---|
| 5 | Règles de rédaction et auteurs à faire apparaître (nom, fonction, profil public) ? | Mode livraison ou fiches CMS | texte libre | |
| 6 | Qu'est ce que je peux faire en votre nom pendant l'audit ? (je vous redemanderai la liste exacte avant chaque action) | Navigateur disponible | choix multiples | Récupérer l'export de la Search Console · Interroger ChatGPT, Gemini et Perplexity avec vos comptes (panel GEO) · Soumettre les URL à l'indexation après mise en ligne |
| 7 | Y a t il eu des mises en ligne ou des refontes récentes (dates) ? | Toujours utile, sinon les lire dans l'historique | texte libre | |

Les réponses à la question 6 donnent l'intention, pas l'accord final : chaque action reste confirmée au moment de la faire, liste à l'appui.

## Modèle de fiche contexte

Remplir après l'accueil, puis proposer de l'enregistrer (document de projet, fichier `contexte-site` (fichier Markdown) à côté des fichiers du site, ou mémoire).

```markdown
# Contexte SEO de <domaine>
Mise à jour : <date>

## Site
- Domaine principal et version canonique (https, avec ou sans www) :
- Technologie : site statique, framework (lequel), CMS (lequel)
- Hébergement et mise en ligne (exemple : Netlify par zip, Vercel par dépôt, CMS) :
- URL propres ou en .html, fichier de redirections :
- Langue et pays visés :

## Accès
- Search Console : type de propriété (domaine ou préfixe d'URL) et identifiant
- Bing Webmaster : site ajouté oui ou non
- Clé IndexNow : nom du fichier de clé à la racine, ou à créer
- Navigateur pour l'audit : Claude in Chrome, navigateur intégré, aucun
- Autorisations données à l'accueil (export, panel GEO, soumissions) :

## Business
- Offres et pages qui rapportent (URL) :
- Marque et variantes, pour le filtre marque (regex) :
- Concurrents connus :
- Requêtes et thèmes prioritaires :

## Contenu
- Gabarit d'article de référence (URL ou fichier) :
- Auteurs (nom, fonction, profil public pour sameAs) :
- Règles de rédaction (registre, tutoiement, mots ou signes proscrits, longueur) :
- Sources de vérité pour les prix et les faits :

## Historique
- Passes précédentes (dates, versions, changements) :
- KPI de départ et cibles :
- Décisions en attente :
```
