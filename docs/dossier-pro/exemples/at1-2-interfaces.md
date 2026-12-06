---
activite: 1
exemple: 2
service: Formation CDA — projet Guitar App, interface Next.js
du: 2026-05-21
au: 2026-12-06
---
## Tâches
Un guitariste qui apprend a besoin de voir les gammes et les accords sur le manche, puis d'entendre les enchaînements d'accords. Je conçois pour cela des interfaces interactives en React.

- Je développe le manche interactif : `FretBoard.tsx` affiche les notes de la gamme et un clic sur une case (`FretCell.tsx`) définit la fondamentale.
- Sur la page Accords, `CagedFretboard.tsx` montre la forme CAGED choisie et `ChordDiagram.tsx` dessine le diagramme de l'accord en SVG. Les notes sont colorées selon leur degré, avec une légende calculée dans `lib/degrees.ts`.
- Je crée le lecteur de progressions `ProgressionPlayer.tsx` : lecture et pause, tempo de 40 à 200 BPM, nombre de temps par accord, boucle, métronome avec un premier temps accentué et deux curseurs de volume (accords et métronome). Le son est produit avec l'API Web Audio dans `lib/chord-audio.ts`, et les réglages sont conservés dans le `localStorage` par un store lu avec `useSyncExternalStore`.
- J'améliore l'ergonomie : thème clair ou sombre mémorisé dans un cookie lu par le serveur, interface bilingue français et anglais, mise en page adaptée au mobile et focus clavier visible sur les boutons de navigation.

**Difficulté.** Le réglage « temps par accord » ne s'applique pas toujours : chaque modification réécrit tous les réglages à partir d'une copie lue au rendu précédent, qui peut être périmée. Je corrige ce défaut en fusionnant chaque modification sur l'état courant du store (fonction `updatePlaybackPrefs` dans `lib/playback-prefs.ts`) et en relisant ce store à chaque temps du minuteur. Dans la même correction, le lecteur se recentre à l'écran quand l'utilisateur clique sur « Lire » depuis l'accueil. Un test Vitest vérifie désormais qu'une mise à jour n'écrase pas les autres réglages.

**Sécurité.** React échappe les textes affichés et le code n'utilise jamais `dangerouslySetInnerHTML`. Les formulaires de presets ne s'affichent que pour un utilisateur connecté, et le serveur revérifie la session avant toute écriture.

Résultat : les 10 tests de `lib/playback-prefs.ts` passent, et l'interface est utilisable sur ordinateur comme sur téléphone.

## Moyens
React 19.2.4 et Next.js 16 (App Router) en TypeScript, Tailwind CSS 4, API Web Audio du navigateur, SVG pour les diagrammes, Vitest 5 avec jsdom pour les tests unitaires. Outils : Cursor, navigateur et ses outils de développement, GitHub. Documentation : documentation de React et documentation embarquée de Next.js.

## Avec qui
Je développe ces interfaces individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Seul en partie au début du projet, je m'appuie ensuite sur l'assistant IA de Cursor pour générer des composants, relire mon code et diagnostiquer les défauts d'affichage ou de lecture. Je teste chaque écran dans le navigateur et je sais expliquer chaque modification.

## Informations complémentaires
Voir le document illustratif n° 1 : capture de la page Accords avec le manche CAGED, le diagramme d'accord et le lecteur de progressions.
