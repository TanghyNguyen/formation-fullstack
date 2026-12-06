---
activite: 2
exemple: 2
service: Formation CDA — projet Guitar App, architecture front, API et données
du: 2026-07-15
au: 2026-12-06
---
## Tâches
En juillet 2026, Guitar App doit passer d'un front Next.js seul à une application qui calcule la théorie musicale, interroge une IA et enregistre des données par utilisateur. Je définis donc une architecture en couches, décrite dans `docs/dossier-pro/conception/architecture.md`.

- **Découper en couches.** La présentation repose sur des composants client React. Next.js 16, déployé sur Vercel, joue le rôle d'intermédiaire côté serveur : composants serveur, server actions et authentification Google avec Auth.js. La logique musicale est isolée dans une API FastAPI déployée sur Render. Les données sont dans PostgreSQL sur Neon, et un cache Redis sur Upstash conserve les progressions générées par le modèle de langage Groq.
- **Justifier les choix.** En Python, la logique musicale est testable sans interface et réutilisable par un autre client. Les données musicales, publiques et sans secret, sont demandées directement par le navigateur à l'API grâce à `NEXT_PUBLIC_GUITAR_API_URL`, ce qui évite un aller-retour par Vercel. Les presets, eux, ne passent que par les server actions : l'API ne reçoit ni session ni identifiant d'utilisateur.
- **Sécuriser.** CORS n'autorise que `localhost:3000` et les domaines Vercel du projet, avec les seules méthodes GET et POST (`main.py`). Les sessions sont stockées en base, donc révocables. Chaque secret reste du côté qui l'utilise : la chaîne de connexion et les secrets OAuth côté Next.js, la clé Groq et le jeton Upstash lus uniquement dans les variables d'environnement de l'API.

**Difficulté.** L'URL de l'API est publique : un script peut donc épuiser le quota gratuit de Groq. J'ajoute une limitation d'appels sur `POST /recommend/chords` (`rate_limit.py`) : 10 appels réels à l'IA par minute et par client, puis HTTP 429. Pour identifier le client derrière le proxy de Render, je retiens la dernière entrée de l'en-tête `X-Forwarded-For`, celle que le proxy de Render est censé ajouter, car les précédentes peuvent être falsifiées (hypothèse d'un seul proxy de confiance, documentée dans `securite.md`). Je protège aussi le compteur par un verrou, car FastAPI exécute les routes synchrones dans plusieurs threads.

Résultat : chaque couche se déploie séparément, et les tests de `tests/test_rate_limit.py` passent en intégration continue.

## Moyens
Next.js 16.2.6 et Auth.js (`next-auth` 5 bêta) avec l'adaptateur Prisma ; FastAPI et son middleware CORS ; Prisma 7.8 et PostgreSQL (Neon) ; `upstash-redis` ; Groq via la bibliothèque `openai`. Hébergement : Vercel, Render, Neon, Upstash. Outils : Mermaid pour le schéma, GitHub Actions, Cursor. Documentation : Next.js, FastAPI, Render, OWASP Top 10.

## Avec qui
Je conçois cette architecture individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Au début du projet, je code en partie seul en TypeScript ; pour l'architecture, je m'appuie ensuite sur l'assistant IA de Cursor pour comparer des options, relire la configuration et diagnostiquer les problèmes de déploiement. Les choix finaux sont les miens et je sais les justifier.

## Informations complémentaires
Voir le document illustratif n° 2 : schéma d'architecture. Limite assumée : la mise en veille de l'offre gratuite de Render provoque un démarrage à froid de 30 à 60 secondes.
