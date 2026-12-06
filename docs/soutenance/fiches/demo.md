# Démo — Dix minutes sur l'application déployée

## En une phrase

Je suis la diapositive 22 sur la version déployée, avec une parade si Groq ou la session Google
manque.

## Questions probables

### Quel est le script de la diapositive 22 ?

Je reste sur l'application déployée, dans un ordre fixe, et je m'arrête à dix minutes. Gammes :
une fondamentale, une gamme, les couleurs. Je réduis la fenêtre pour le défilement. Accords :
une forme CAGED, le diagramme suit. Recommandation : je lance une proposition. Lecteur : tempo,
temps par accord, métronome, boucle. Un preset seulement si la session Google est déjà ouverte.
Je n'ouvre pas les tableaux de bord.

### Que faire si Groq ou le réseau échoue ?

Ce n'est pas un incident. Le repli par règles est une fonctionnalité, et je le dis en
l'utilisant. La proposition vient de `recommend_fallback.py`. `OPENAI_FALLBACK` dans `main.py`
autorise ce chemin. Je montre le message à l'écran. Je ne change pas de sujet et je n'ouvre pas
les journaux. Je poursuis le lecteur avec cette progression de secours. Le scénario reste le
même.

### Que faire si la session Google n'est pas ouverte ?

Je ne lance pas une connexion Google en direct. Je reviens à la diapositive du `deleteMany` et
j'ouvre `app/actions/presets.ts`. Je montre `requireUserId`, puis le filtre `{ id, userId }`.
Manche, accords et lecteur fonctionnent sans compte. Je reste dessus.
`messages/fr.ts` demande de se connecter pour enregistrer.

## Fichiers à savoir ouvrir

- `semaine-02-guitar-app/components/FretBoard.tsx`
- `semaine-02-guitar-app/components/CagedFretboard.tsx`
- `semaine-03-guitar-api/recommend_fallback.py`
- `semaine-03-guitar-api/main.py`
- `semaine-02-guitar-app/app/actions/presets.ts`

## À ne pas dire

Que le repli est une démo ratée, que je me connecte à Google maintenant, que ces dix minutes
prouvent les 17 recettes, ou « voici mes maquettes ».
