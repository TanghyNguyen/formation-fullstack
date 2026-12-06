# Analyse des besoins — Guitar App

## Persona

**Léa, 24 ans, guitariste intermédiaire.** Elle joue depuis deux ans, connaît ses accords ouverts, mais ne sait pas quelles gammes utiliser pour improviser ni comment déplacer un accord sur le manche. Elle s'entraîne sur son ordinateur ou sa tablette, souvent avec un métronome.

## User stories

| N° | En tant que… | je veux… | afin de… | Critères d'acceptation |
|---|---|---|---|---|
| US1 | guitariste | afficher une gamme sur le manche à partir d'une fondamentale | savoir où placer mes doigts | 22 gammes ; notes colorées par degré ; option bémols |
| US2 | guitariste | voir un accord dans ses formes CAGED | jouer le même accord à plusieurs endroits du manche | sélection fondamentale + type ; jusqu'à 5 formes (C, A, G, E, D) selon le type d'accord ; diagramme et manche synchronisés |
| US3 | guitariste | voir les accords diatoniques d'une gamme | comprendre quels accords vont ensemble | 7 accords avec chiffres romains et explication pour les gammes à 7 notes ; harmonisation adaptée pour les autres (pentatonique, blues…) |
| US4 | guitariste | obtenir des progressions proposées par une IA | trouver des idées de morceaux | 3 à 8 accords ; bouton rafraîchir ; repli sans IA en cas d'erreur |
| US5 | guitariste | écouter une progression en boucle avec métronome | m'entraîner en rythme | BPM 40–200 ; temps par accord 1–16 ; choix des temps du clic ; volumes séparés (accords, métronome) ; réglages conservés |
| US6 | utilisateur connecté | enregistrer mes gammes, accords et progressions | les retrouver plus tard | connexion Google ; liste personnelle ; suppression de mes seuls presets |
| US7 | utilisateur anglophone | utiliser l'application en anglais | comprendre l'interface | bascule FR/EN mémorisée |
| US8 | utilisateur | choisir un thème clair ou sombre | jouer dans de bonnes conditions de lumière | bascule mémorisée |

## Maquettes à réaliser (candidat, Figma ou Excalidraw)

1. **Page Gammes (desktop)** : barre de navigation ; sélecteurs fondamentale / gamme / bémols / degrés ; manche ; boutons de navigation de section ; blocs Harmonisation et Progressions IA.
2. **Page Accords (desktop)** : lecteur de progression en haut ; sélecteurs ; formes CAGED ; diagramme ; bibliothèque d'accords.
3. **Page Gammes (mobile)** : sélecteurs empilés, manche défilant horizontalement.

Exporter les maquettes en PNG dans `docs/dossier-pro/conception/maquettes/`.

## Contraintes

- Accessible au clavier, contrastes suffisants dans les deux thèmes.
- Fonctionne sans compte (consultation) ; compte requis uniquement pour enregistrer.
- Budget nul : hébergement sur offres gratuites.
