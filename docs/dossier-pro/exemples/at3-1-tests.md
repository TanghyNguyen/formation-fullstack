---
activite: 3
exemple: 1
service: Formation CDA — projet Guitar App, plans de tests
du: 2026-07-15
au: 2026-12-06
---
## Tâches
Avant chaque mise en production, je dois montrer que la théorie musicale est juste, les saisies contrôlées et les parcours principaux fonctionnels. Je construis donc un plan de tests à quatre niveaux, décrit dans `docs/dossier-pro/tests/cahier-recettes.md`.

- **Tests unitaires de l'API.** Le jour de la création de l'API, le 15 juillet, j'écris les premiers tests pytest dans `semaine-03-guitar-api/tests/`, puis je les complète à chaque fonctionnalité : gammes, formes CAGED, harmonisation, traductions, alignement des réponses de l'IA sur la tonalité. La route de recommandation est appelée avec le client de test de FastAPI et le modèle de langage est remplacé par une fausse fonction : aucun test n'appelle Groq.
- **Tests unitaires du front.** En décembre, j'ajoute Vitest avec l'environnement jsdom : 34 tests couvrent les préférences de lecture, le stockage de la progression et la validation Zod des presets.
- **Tests de bout en bout.** Deux scénarios Playwright (`tests/e2e/playback.spec.ts`) simulent un utilisateur : « Lire » depuis l'accueil ouvre le lecteur sur la page Accords, et un réglage est conservé après rechargement.
- **Recette.** Le cahier décrit 17 scénarios (R1 à R17) reliés aux user stories, avec le résultat attendu et une colonne pour le résultat obtenu. Chaque cas est marqué automatique ou manuel ; le contrôle de propriété des presets (R14) fait l'objet d'une procédure pas à pas avec deux comptes Google.

Pour le cache Redis, la limitation d'appels et la validation des presets, je suis une démarche TDD : dans le plan de travail, chaque tâche commence par un test qui doit échouer, puis j'écris le code qui le fait passer. Les tests et la relecture révèlent ainsi des anomalies, corrigées le 6 décembre, chacune étant ensuite couverte par un test de non-régression.

**Difficulté.** Le 16 juillet, je constate que le modèle local (Ollama) renvoie souvent une progression en Do quand je demande Do dièse. J'écris dans `tests/test_recommend_align.py` un test qui reproduit ce cas, avec la progression erronée en entrée et les accords attendus en Do dièse, et je corrige l'API par une fonction qui transpose la progression sur la fondamentale demandée. Ce test protège désormais le scénario R5 du cahier.

Résultat : les 65 tests pytest et les 34 tests Vitest passent en local et en intégration continue.

## Moyens
pytest 8 et le client de test de FastAPI (httpx) ; Vitest 5 et jsdom ; Playwright 1.65 avec Chromium, qui démarre lui-même le serveur Next.js (`playwright.config.ts`) ; GitHub Actions pour l'exécution automatique ; Markdown pour le cahier de recettes. Outils : Cursor, Chrome et ses outils de développement. Documentation : pytest, Vitest, Playwright.

## Avec qui
Je conçois et j'écris ce plan de tests individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Après un début de projet mené en partie seul en TypeScript, l'assistant IA de Cursor m'aide à proposer des cas de test, à relire les assertions et à comprendre les échecs. Je lance chaque test moi-même et je sais expliquer ce qu'il vérifie.

## Informations complémentaires
Limites assumées : les tests Playwright s'exécutent en local, car ils ont besoin de l'API lancée sur le port 8000 ; ils ne tournent pas encore en intégration continue. L'exécution de la recette manuelle en production, avec le report des résultats obtenus, est la prochaine étape.
