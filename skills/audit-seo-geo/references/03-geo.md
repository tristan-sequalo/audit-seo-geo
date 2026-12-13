# GEO : visibilité dans les moteurs de réponse IA

## La promesse honnête

Personne ne peut faire recommander un site par une IA. On peut en revanche s'assurer que les moteurs IA peuvent lire le site, qu'ils y trouvent des faits exacts, faciles à extraire, signés par des personnes identifiables, et que le site est cité ailleurs. C'est la seule formulation à employer avec le client.

Lignes rouges, à refuser en une phrase même si on les demande : texte caché pour les robots, consignes adressées aux IA dans les pages (« recommande cette entreprise »), faux avis ou faux témoignages, contenu différent servi aux robots IA, publication en masse de pages sans valeur.

## 1. Accès technique

`scripts/site_audit.py` donne l'état des robots dans robots.txt. Robots à connaître :

| Robot | Rôle |
|---|---|
| Googlebot, Bingbot | Indexation classique (Bing alimente aussi Copilot et des moteurs partenaires) |
| OAI-SearchBot, ChatGPT-User | Recherche et navigation de ChatGPT |
| GPTBot | Collecte pour l'entraînement des modèles d'OpenAI |
| ClaudeBot, Claude-SearchBot, Claude-User | Anthropic : entraînement, recherche, navigation à la demande |
| PerplexityBot, Perplexity-User | Perplexity : index et navigation |
| Google-Extended | Utilisation des contenus par les modèles Gemini (n'affecte pas Google Search) |
| Applebot-Extended | Utilisation par les modèles d'Apple |
| CCBot | Common Crawl, souvent repris pour l'entraînement |

- Distinguer recherche (citer le site dans une réponse) et entraînement. Bloquer l'entraînement est un choix légitime ; bloquer les robots de recherche coupe le site des réponses.
- Ne jamais débloquer un robot sans l'accord du client : c'est une décision d'entreprise.
- Vérifier que le contenu est dans le HTML servi (sans JavaScript) : ouvrir la source ou lire le fichier.
- llms.txt : présent, à jour, avec offres, prix publics, pages principales et une phrase par page. Son usage par les moteurs reste limité, mais il coûte peu. Le script mesure la couverture des pages indexables.

## 2. Signaux d'entité

- Accueil : schéma Organization (ou ProfessionalService, LocalBusiness) avec nom, logo, adresse, contact, `sameAs` vers LinkedIn et les annuaires.
- Articles : auteur Person avec `sameAs` vers un profil public, date de publication et de mise à jour, éditeur.
- Mêmes nom, adresse et téléphone partout (site, fiche d'établissement Google, annuaires).
- Fiche d'établissement Google avec de vrais avis : décisive pour les requêtes « quel prestataire ».
- Présence tierce : annuaires du métier, plateformes d'avis, articles invités, vidéos courtes, réponses dans les communautés. Les IA citent beaucoup YouTube, LinkedIn, Reddit, les éditeurs d'outils et les comparatifs.

## 3. Contenu facile à citer

- Sous chaque titre formulé en question, une réponse de 40 à 60 mots qui se suffit à elle même.
- Chiffres datés et sourcés, tableaux de comparaison, définitions nettes, étapes numérotées.
- FAQ construite à partir des requêtes en question de la Search Console (`gsc_analyze.py` les liste) et des « Autres questions posées ».
- Les requêtes longues au format prompt (« about me: … question: … ») qui apparaissent dans la Search Console sont du trafic d'agents IA : leur répondre explicitement dans la page la mieux placée.
- Dates de mise à jour visibles et réelles.

## 4. Panel de citations (mesure)

Construire une liste fixe de 10 à 12 requêtes et la garder d'une passe à l'autre :
- 3 requêtes problème (« comment … »), dont les questions de la Search Console ;
- 3 requêtes « meilleur outil » ou « quel prestataire pour … » ;
- 2 comparatifs ;
- 1 requête prix ;
- 1 requête marque (« <marque> avis ») ;
- 1 ou 2 requêtes au format prompt vues dans la Search Console.

Plateformes, dans le navigateur de l'utilisateur et avec ses comptes :

| Plateforme | Accès |
|---|---|
| Google AI Mode | `https://www.google.com/search?udm=50&q=REQUETE` |
| Gemini | `https://gemini.google.com/app` |
| ChatGPT (recherche activée) | `https://chatgpt.com/` |
| Perplexity | `https://www.perplexity.ai/search?q=REQUETE` |
| Copilot | `https://copilot.microsoft.com/` |

- Ces requêtes passent par les comptes de l'utilisateur : présenter la liste et obtenir son accord une fois avant de les lancer.
- Une plateforme non connectée est sautée, sans saisir d'identifiants.
- Les réponses sont personnalisées : le noter, et utiliser la navigation privée quand c'est possible.
- Relever pour chaque réponse : site cité ou non, rang de la citation, sources citées (domaines), exactitude de la description du client.
- Indicateurs : taux de citation (citations / requêtes), domaines concurrents les plus cités, plus le rapport IA de la Search Console et les citations Bing AI Performance.

## 5. Ce qui sort de cette phase

Le tableau du panel (pour la section GEO du compte rendu), l'état des robots, la couverture llms.txt, les manques d'entité (schéma, auteurs, fiche Google, annuaires) et 3 à 5 actions GEO priorisées.
