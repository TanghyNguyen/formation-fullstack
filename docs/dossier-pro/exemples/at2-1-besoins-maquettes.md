---
activite: 2
exemple: 1
service: Formation CDA — projet Guitar App, analyse des besoins et maquettes
du: 2026-05-15
au: 2026-12-06
---
## Tâches
Avant de coder les écrans de Guitar App, je dois savoir à qui l'application s'adresse et ce que cet utilisateur attend de chaque page.

- Je définis un persona : Léa, 24 ans, guitariste intermédiaire. Elle connaît ses accords ouverts, mais ne sait pas quelles gammes utiliser pour improviser ni comment déplacer un accord sur le manche ; elle s'entraîne sur ordinateur ou sur tablette, souvent avec un métronome.
- Je rédige huit user stories au format « En tant que… je veux… afin de… », chacune avec des critères d'acceptation vérifiables : 22 gammes affichées sur le manche, de 3 à 8 accords par progression proposée par l'IA, tempo de 40 à 200 BPM, suppression de ses seuls presets pour un utilisateur connecté.
- Je fixe les contraintes : consultation possible sans compte, connexion Google exigée uniquement pour enregistrer, navigation au clavier, contrastes suffisants dans les deux thèmes, et budget nul, donc hébergement sur des offres gratuites.
- Je dessine des maquettes fil de fer de la page Gammes et de la page Accords sur ordinateur, puis de la page Gammes sur mobile : emplacement des sélecteurs, du manche, du lecteur de progressions et des blocs Harmonisation et Progressions IA.

**Difficulté.** Un manche de guitare est beaucoup plus large qu'un écran de téléphone. Sur la maquette mobile, j'empile les sélecteurs et je fais défiler le manche horizontalement, sans faire déborder la page ; ce choix est appliqué dans `FretBoard.tsx` et `CagedFretboard.tsx`. De plus, les besoins évoluent pendant le projet : le lecteur et les progressions IA n'apparaissent qu'en juillet. Je consolide donc l'analyse dans `docs/dossier-pro/conception/besoins.md`, en vérifiant chaque critère sur l'application livrée.

Résultat : chaque user story correspond à une fonctionnalité livrée. Par exemple, l'entraînement en rythme mène au lecteur `ProgressionPlayer.tsx`, et l'enregistrement des presets aux server actions de `app/actions/presets.ts`. Le cahier de recettes reprend ces user stories : chacun de ses 17 scénarios indique la user story qu'il vérifie, sauf le scénario du repli sans IA.

## Moyens
Markdown pour la rédaction des besoins, des user stories et du cahier de recettes ; un outil de maquettage pour les fils de fer, exportés en PNG ; l'application en cours de développement et les outils de développement du navigateur pour confronter les maquettes au rendu réel sur ordinateur et en vue mobile. Cursor comme éditeur, Git et GitHub pour versionner les documents. Méthode : user stories avec critères d'acceptation.

## Avec qui
Je mène cette analyse individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Au début du projet, je travaille en partie seul en TypeScript ; j'utilise ensuite l'assistant IA de Cursor pour reformuler des user stories et relire les critères d'acceptation. Je confronte chaque critère à l'application réelle et je sais justifier chaque choix de maquette.

## Informations complémentaires
Le persona et la contrainte de budget orientent aussi l'architecture : hébergement gratuit sur Vercel, Render et Neon (voir l'exemple suivant).
