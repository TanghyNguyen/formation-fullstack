---
activite: 1
exemple: 3
service: Formation CDA — projet Guitar App, API FastAPI
du: 2026-07-15
au: 2026-11-19
---
## Tâches
La théorie musicale de Guitar App doit être juste, testable et indépendante de l'interface. Je la regroupe donc dans une API FastAPI, `semaine-03-guitar-api`, organisée en modules métier.

- `scales.py` définit 22 gammes par leurs intervalles et calcule leurs notes à partir de n'importe quelle tonique ; `caged.py` calcule les cases des formes CAGED ; `degrees.py` associe chaque note à son degré.
- `harmonize.py` harmonise une gamme de sept notes par empilement de tierces et bascule en mode « adapté » pour les gammes plus courtes, comme le blues ou la pentatonique.
- `recommend_fallback.py` génère des progressions par règles, selon le mode de la gamme ; `recommend_ai.py` demande des progressions à un modèle de langage via Groq, choisi par `llm_provider.py`.

**Validation.** Les entrées sont contrôlées par Pydantic dans `main.py` : la tonique est un entier de 0 à 11 et le nombre d'accords est compris entre 3 et 8. La réponse du modèle n'est jamais utilisée telle quelle : je la valide avec des modèles Pydantic, j'écarte les types d'accords inconnus et je vérifie que chaque accord appartient à la gamme.

**Difficulté.** Le modèle renvoie souvent ses progressions en do, quelle que soit la tonique demandée. Le 16 juillet, je repère l'accord de tonique grâce au chiffrage romain, je transpose la progression vers la tonique choisie et je la rejette si elle sort de la gamme. Le 19 novembre, je corrige un second défaut : une progression plus courte que demandé était acceptée. Elle est désormais écartée, et un test couvre chaque cas.

**Sécurité et robustesse.** Si le fournisseur échoue, l'API répond avec les progressions par règles, ce que la variable `OPENAI_FALLBACK` permet de désactiver. La clé `GROQ_API_KEY` n'existe que dans les variables d'environnement, et une clé absente produit un message générique.

Résultat : chaque module métier a son fichier de tests pytest (`tests/test_harmonize.py`, `tests/test_recommend_align.py`…) ; aujourd'hui, les 65 tests de l'API passent.

## Moyens
Python (3.12 en intégration continue), FastAPI 0.115 ou plus avec Pydantic, Uvicorn, la bibliothèque `openai` pour interroger Groq (compatible avec son API), python-dotenv et pytest 8, d'après `requirements.txt`. Outils : Cursor, documentation interactive `/docs` générée par FastAPI, GitHub. Documentation : documentation officielle de FastAPI et de Pydantic.

## Avec qui
Je travaille individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Après un début de projet mené en partie seul, l'assistant IA de Cursor me sert d'outil pour générer du code, relire mes modifications et diagnostiquer les réponses incorrectes du modèle. Je vérifie les règles musicales, j'écris ou relis chaque test et je sais expliquer chaque fonction.

## Informations complémentaires
Le même code peut aussi utiliser Ollama en local ou OpenAI, selon la variable `AI_PROVIDER`.
