---
activite: 1
exemple: 4
service: Formation CDA — projet Guitar App, organisation du projet
du: 2026-05-15
au: 2026-12-06
---
## Tâches
Guitar App évolue sur plusieurs mois, d'un front Next.js à une application full-stack avec une API Python et des fonctions d'IA. Pour garder le projet maîtrisable, je l'organise en phases courtes, chacune terminée par un livrable déployé.

- **Planifier par phases.** Le 10 juin 2026, je rédige `semaine-02-guitar-app/PLAN.md` pour la phase 2 : quatre semaines (A à D) découpées en sessions (A1, A2, B1…), chacune avec un livrable, des cases à cocher et les notions à maîtriser. Les décisions sont consignées en tête du plan : base Neon, Prisma, authentification Google avec Auth.js. Les phases 3 et 4 suivent dans `PLAN-PHASE-3.md` et `PLAN-PHASE-4.md`.
- **Spécifier avant de coder.** Pour les évolutions plus importantes, j'écris d'abord une spécification, puis un plan découpé en tâches, rangés dans `docs/superpowers/specs/` et `docs/superpowers/plans/`. Le 21 juillet, je traite de cette façon la navigation de l'accueil, ainsi que les volumes et le métronome du lecteur. Je relis et teste chaque tâche avant de passer à la suivante.
- **Tracer le travail.** Chaque modification fait l'objet d'un commit conventionnel (`feat`, `fix`, `docs`, `test`, `ci`…) : plus de 80 commits depuis le 15 mai ; 60 concernent le front et 25 l'API, certains touchant les deux. L'intégration continue GitHub Actions sert de garde-fou : un push qui casse les tests ou les types est signalé immédiatement.

**Difficulté.** Le temps de formation est limité et les idées dépassent ce qu'il permet de livrer. Je priorise donc la fonctionnalité qui rend l'application réellement full-stack, les presets enregistrés par utilisateur, et je reporte l'intégration de la bibliothèque shadcn/ui : l'interface native suffit pour la phase 2, et ce report est noté dans `PLAN.md`. J'applique le même principe dans la spécification du lecteur, qui se limite à deux curseurs de volume, sans volume général ni bouton muet, et livre les fonctionnalités en deux étapes.

Résultat : les quatre semaines de la phase 2 et les phases 3 et 4 sont marquées comme terminées dans leurs plans, conformément au principe « un livrable déployé à chaque palier » inscrit dans `PLAN.md`.

## Moyens
Git et GitHub pour le versionnement, GitHub Actions pour l'intégration continue, Markdown pour les plans, les spécifications et les README, Vercel pour publier chaque palier du front. Cursor pour l'édition et l'assistance IA. Convention de commits : Conventional Commits. Suivi de l'avancement par des cases à cocher dans les plans, mises à jour à la fin de chaque session.

## Avec qui
Je mène ce projet seul, dans le cadre de ma formation au C2RT, sous le suivi des formateurs. Au début du projet, je travaille en partie seul ; l'assistant IA de Cursor m'accompagne ensuite comme outil pour rédiger les spécifications, relire le code et diagnostiquer les erreurs. Je reste responsable des priorités, du découpage et de la validation de chaque tâche.

## Informations complémentaires
Le dossier professionnel lui-même suit cette démarche : une spécification et un plan datés du 6 décembre 2026, réalisés tâche par tâche.
