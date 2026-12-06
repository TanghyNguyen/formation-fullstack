# Cahier de recettes — Guitar App

Environnement : production (https://formation-fullstack.vercel.app), navigateur Chrome desktop, sauf mention contraire. Date d'exécution : [à remplir].

## Stratégie de tests

| Niveau | Outil | Périmètre | Exécution |
|---|---|---|---|
| Unitaire API | pytest (65 tests, `semaine-03-guitar-api/tests/`) | gammes, CAGED, degrés, harmonisation, i18n, fournisseurs IA, validation et alignement des réponses IA, repli sans IA, cache (dont l'avertissement sans Upstash), limitation d'appels (dont la route HTTP 429 et l'absence de consommation du quota sur un résultat en cache) | CI à chaque push sur `main` et à chaque pull request |
| Unitaire front | Vitest (34 tests, `semaine-02-guitar-app/tests/unit/`) | préférences de lecture, stockage de la progression, validation des presets (Zod) | CI à chaque push (`pnpm test`), après `pnpm typecheck` |
| Bout en bout | Playwright (2 tests, `semaine-02-guitar-app/tests/e2e/playback.spec.ts`) | parcours Accueil → « Lire » → lecteur visible sur la page Accords ; réglage « Temps / accord » conservé après rechargement | local (`pnpm test:e2e`, API lancée sur le port 8000), avant mise en production |
| Recette manuelle | ce document | fonctionnalités utilisateur | avant chaque mise en production |

## Scénarios

Colonne « Type » : **Auto** = couvert par un test automatisé (fichier indiqué) ; **Manuel** = vérifié à la main dans le navigateur. Un cas « Auto » est aussi rejoué à la main lors de la recette.

| N° | US | Type | Scénario | Résultat attendu | Résultat obtenu |
|---|---|---|---|---|---|
| R1 | US1 | Manuel | Choisir la fondamentale E (Mi), gamme Pentatonique mineure | 5 notes par octave sur le manche (E, G, A, B, D), fondamentale E mise en évidence | |
| R2 | US1 | Manuel | Fondamentale E, gamme Majeure, cocher « Bémols » | F#, G#, C#, D# deviennent Gb, Ab, Db, Eb | |
| R3 | US2 | Auto + Manuel (`tests/test_caged.py`) | Page Accords, fondamentale A (La), accord mineur, forme E | diagramme et manche affichent la même forme | |
| R4 | US3 | Auto + Manuel (`tests/test_harmonize.py`) | Fondamentale C (Do), gamme Majeure, section Harmonisation diatonique | 7 accords, de I à vii° | |
| R5 | US4 | Auto + Manuel (`tests/test_recommend_align.py`) | Section Progressions d'accords (IA), 5 accords | chaque progression compte exactement 5 accords | |
| R6 | US4 | Auto + Manuel (`tests/test_rate_limit.py`, `tests/test_cache.py`) | a) Cliquer « Rafraîchir » plus de 10 fois en moins d'une minute (chaque rafraîchissement appelle l'IA ; le chargement initial ne compte que s'il n'était pas en cache). b) Puis revenir sur une gamme / fondamentale déjà affichée | a) nouvelles propositions jusqu'à la 10e demande non servie par le cache ; ensuite l'API répond HTTP 429 et l'interface affiche « Impossible de charger les progressions IA pour le moment. » ; nouvel essai possible après une minute. b) les progressions en cache s'affichent même pendant la limitation (seuls les appels réels à l'IA consomment le quota) | |
| R7 | US5 | Manuel | Lire une progression, régler 2 temps par accord | l'accord change tous les 2 temps | |
| R8 | US5 | Manuel | Activer le métronome, décocher le temps 3 dans « Temps du clic » | pas de clic sur le temps 3 | |
| R9 | US5 | Auto (`tests/e2e/playback.spec.ts`, `tests/unit/playback-prefs.test.ts`) | Sur l'accueil, « Lire » une progression ; régler « Temps / accord » à 6 ; recharger | le lecteur est visible sur la page Accords ; la valeur 6 est conservée | |
| R10 | US6 | Manuel | Non connecté : chercher à enregistrer une progression | message « Connecte-toi pour enregistrer cette progression. », aucun formulaire d'enregistrement | |
| R11 | US6 | Manuel | Se connecter avec Google | retour sur l'application, bouton « Se déconnecter » affiché | |
| R12 | US6 | Manuel | Connecté : enregistrer un preset de gamme (bouton « Sauvegarder »), puis le supprimer (« Supprimer », confirmer) | le preset apparaît dans la liste, puis disparaît après confirmation | |
| R13 | US6 | Auto (`tests/unit/preset-schema.test.ts`) + Manuel | Envoyer un preset invalide (nom vide, fondamentale hors 0 à 11, type inconnu) | rien n'est enregistré. Le message en français est vérifié au niveau unitaire (`preset-schema.test.ts`) ; dans l'interface, `createPreset` est une action de formulaire sans gestion d'erreur, donc en production Next.js affiche une erreur générique | |
| R14 | US6 | Manuel | Propriété des presets : voir la procédure ci-dessous | le preset de l'utilisateur A n'est pas supprimé par l'utilisateur B | |
| R15 | US7 | Manuel | Basculer en EN | libellés et noms de gammes en anglais ; langue conservée après rechargement | |
| R16 | US8 | Manuel | Basculer en thème clair puis recharger | thème conservé | |
| R17 | — | Manuel, en local (`tests/test_recommend_fallback.py` couvre le générateur) | Lancer l'API en local avec `AI_PROVIDER=groq` (le fournisseur par défaut est `ollama`) et une clé `GROQ_API_KEY` invalide, demander des progressions | progressions de repli affichées avec le message « IA indisponible — progressions de secours affichées. » | |

## Procédure R14 : un utilisateur ne peut pas supprimer le preset d'un autre

Ce contrôle d'accès (filtre `{ id, userId }` dans `deletePreset`, `app/actions/presets.ts`) n'est couvert par aucun test automatisé : il est vérifié à la main. Deux comptes Google sont nécessaires (A et B), dans deux profils Chrome distincts.

1. Profil A : se connecter, enregistrer un preset de gamme « Preset A ».
2. Relever l'identifiant de « Preset A » dans la base (console Neon, table `presets`, ou `pnpm prisma studio` en local).
3. Profil B : se connecter, enregistrer un preset « Preset B », ouvrir les outils de développement (onglet Réseau), puis supprimer « Preset B ».
4. Dans l'onglet Réseau, repérer la requête POST de la server action (en-tête `Next-Action`, corps `["<id de Preset B>"]`) ; clic droit → « Copy as fetch ».
5. Dans la console du profil B, coller la requête en remplaçant l'identifiant par celui de « Preset A », puis l'exécuter.
6. Résultat attendu : la requête aboutit sans erreur visible (la suppression filtrée ne trouve aucune ligne), mais « Preset A » est toujours présent dans la base et dans la liste du profil A après rechargement.
7. Contre-épreuve : déconnecté, rejouer la même requête : la server action échoue (erreur serveur générique en production : Next.js masque le message `Unauthorized`), rien n'est supprimé.
