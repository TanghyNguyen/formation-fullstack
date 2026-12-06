---
activite: 3
exemple: 3
service: Formation CDA — projet Guitar App, chaîne d'intégration et de livraison
du: 2026-07-18
au: 2026-12-06
---
## Tâches
Je livre Guitar App par petites étapes, souvent plusieurs fois par jour. Pour mettre en production en limitant les risques, je m'appuie sur une chaîne automatisée qui part du dépôt GitHub : intégration continue, déploiements des deux services, puis surveillance.

- **Intégration continue.** Le 18 juillet, je crée le workflow `.github/workflows/ci.yml`, déclenché à chaque push sur `main` et à chaque pull request. Deux jobs indépendants s'exécutent en parallèle : l'un installe les dépendances Python et lance pytest, l'autre installe le front avec `pnpm install --frozen-lockfile` puis vérifie les types. Le 6 décembre, j'ajoute au job du front l'étape `pnpm test`, qui exécute les tests Vitest.
- **Déploiement continu.** Vercel et Render sont reliés au même dépôt, chacun sur son dossier racine. Chaque push sur `main` produit un nouveau déploiement immuable du front sur Vercel ; les branches obtiennent un déploiement de prévisualisation avec sa propre adresse.
- **Changement d'hébergeur.** L'API est d'abord déployée sur Railway (`PLAN-PHASE-3.md`), puis sur Render. Le 28 août, je réécris le guide de déploiement pour Render (commit `d5de8f5`) et, le 6 décembre, je retire les dernières mentions de Railway des README.
- **Exploitation.** La route `/health` permet de contrôler que l'API répond. Les journaux de Render reçoivent les avertissements de l'API : panne de Redis, ou cache en mémoire utilisé faute de configuration Upstash, avertissement que j'ajoute le 6 décembre dans `cache.py`.

**Sécurité de la chaîne.** La CI n'utilise aucun secret : la base de données y est remplacée par une adresse factice. Les secrets de production restent dans les variables d'environnement de Vercel et de Render. Le fichier `pnpm-lock.yaml` fige les versions du front, et l'installation échoue s'il ne correspond plus à `package.json`.

**Difficulté.** Les déploiements de prévisualisation de Vercel ont chacun une adresse différente : l'API, qui n'autorise par CORS que `localhost:3000` et le domaine de production, refuse leurs requêtes. Plutôt que d'ouvrir CORS à toutes les origines, j'ajoute dans `main.py` une expression régulière qui n'accepte que les sous-domaines Vercel commençant par le nom du projet.

Résultat : à la date de rédaction, les 33 exécutions de la CI enregistrées sur GitHub depuis le 18 juillet sont toutes réussies, et chaque modification passe par les mêmes contrôles avant d'atteindre la production.

## Moyens
GitHub Actions avec les actions officielles `checkout`, `setup-python`, `setup-node` et `pnpm/action-setup`, et la mise en cache des dépendances ; Python 3.12, Node 22, pnpm 10. Hébergement : Vercel pour le front, Render pour l'API. Middleware CORS de FastAPI, module `logging` de Python. Outils : GitHub, Cursor. Documentation : GitHub Actions, Vercel, Render.

## Avec qui
Je mets en place cette chaîne individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Le projet a commencé en TypeScript avec un travail en partie seul ; pour cette chaîne, l'assistant IA de Cursor m'aide ensuite à écrire le workflow, à lire les journaux d'exécution et à diagnostiquer les erreurs de configuration. Je vérifie chaque exécution et je sais expliquer chaque étape.

## Informations complémentaires
Limites assumées : `requirements.txt` ne fixe que des versions minimales, donc les dépendances de l'API ne sont pas figées comme celles du front ; l'expression régulière CORS accepterait aussi un autre projet Vercel dont le nom commencerait par `formation-fullstack`.
