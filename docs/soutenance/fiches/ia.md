# IA — Ce que fait l'assistant, ce que je fais

## En une phrase

Au début je code en partie seul en TypeScript ; ensuite l'assistant propose, et je relis, je
teste, j'explique.

## Questions probables

### Que fait l'assistant, et que fais-je ensuite ?

Il génère une proposition, il relit une modification, il m'aide à diagnostiquer un test ou une
réponse fausse. Il ne décide pas. Au début, je code en partie seul en TypeScript. Ensuite, cet
outil m'accompagne. Je relis avant d'appliquer. Je lance les tests moi-même. Je dois expliquer
le fichier ouvert. Si je ne sais pas, je le dis et j'ouvre l'endroit du dépôt où c'est écrit
comme non vérifié. Je n'ai pas de liste de fichiers faits seul.

### Quels trois fichiers dois-je expliquer sans notes ?

`app/actions/presets.ts` : `requireUserId`, puis `deleteMany` sur `{ id, userId }`.
`recommend_ai.py` valide le JSON, écarte un type inconnu ou une suite trop courte, puis
transpose. Si rien n'est valide, `main.py` peut servir le repli. La clé Groq n'est pas dans ce
fichier. `.github/workflows/ci.yml` lance pytest et le front. Il ne bloque ni Vercel ni Render.
Je les ouvre sans cette fiche. Une ligne qui m'échappe, je la lis dans l'éditeur.

## Fichiers à savoir ouvrir

- `semaine-02-guitar-app/app/actions/presets.ts`
- `semaine-03-guitar-api/recommend_ai.py`
- `.github/workflows/ci.yml`
- `semaine-03-guitar-api/main.py`

## À ne pas dire

« Sans assistance », ou une liste de fichiers codés seul. L'assistant est un outil. La
validation reste la mienne.
