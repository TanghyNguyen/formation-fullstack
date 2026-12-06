---
activite: 3
exemple: 2
service: Formation CDA — projet Guitar App, documentation du déploiement
du: 2026-07-10
au: 2026-12-06
---
## Tâches
Guitar App se déploie sur plusieurs services : le front sur Vercel, l'API sur Render, la base sur Neon et le cache sur Upstash. Pour pouvoir redéployer l'application sans rien oublier, je prépare et je documente chaque étape du déploiement.

- **Variables d'environnement.** Je recense toutes les variables dans deux fichiers versionnés, `semaine-02-guitar-app/.env.example` et `semaine-03-guitar-api/.env.example`, avec des valeurs factices ; celui de l'API commente chaque groupe : fournisseur d'IA, durée du cache, quota d'appels, Redis facultatif. Les vraies valeurs ne sont saisies que dans les interfaces de Vercel et de Render.
- **Guide de déploiement de l'API.** Je rédige `semaine-03-guitar-api/DEPLOY-GROQ.md` : création de la clé Groq, réglages du service Render présentés dans un tableau (dossier racine, commande de build, commande de démarrage sur le port `$PORT` fourni par la plateforme), variables à saisir, ajout facultatif d'Upstash, puis variables du front sur Vercel. J'y explique pourquoi `NEXT_PUBLIC_GUITAR_API_URL` n'est pas un secret et pourquoi elle impose de redéployer le front, car sa valeur est intégrée au code envoyé au navigateur.
- **Vérification après déploiement.** Le guide fournit les commandes de contrôle : `curl` sur `/health`, qui doit répondre `{"status":"ok"}`, puis un appel à `POST /recommend/chords` dont la réponse doit indiquer `"source": "groq"`. Un tableau de dépannage associe chaque symptôme à sa cause : progressions de secours si la clé manque, erreur CORS, mauvaise URL d'API, première requête lente après la mise en veille.
- **Conditionnement.** Le `Procfile` décrit la commande de démarrage. En novembre, j'ajoute un `Dockerfile` fondé sur l'image `python:3.12-slim` et un fichier `fly.toml` qui contrôle `/health` toutes les 30 secondes, pour pouvoir héberger l'API dans un conteneur.
- **Base de données.** Les scripts `db:migrate` et `db:status` de `package.json` et la procédure de `docs/dossier-pro/conception/bdd.md` décrivent l'application des migrations en production.

**Difficulté.** Le 10 juillet, la mise en production de l'authentification bute sur une vérification d'Auth.js : derrière le proxy de Vercel, la bibliothèque doit accepter l'hôte que ce proxy lui transmet. J'active l'option `trustHost` dans `auth.ts` et j'ajoute la variable `AUTH_URL` au fichier `.env.example`, pour que le réglage soit documenté et reproduit à chaque nouvel environnement.

Résultat : les README et le guide décrivent la reconstruction des deux services étape par étape, et aucun secret ne figure dans le dépôt.

## Moyens
Vercel, Render, Neon et Upstash ; Uvicorn ; Docker et `fly.toml` (conditionnement préparé, non utilisé en production) ; Prisma 7.8 et ses commandes de migration ; `curl` pour les vérifications. Rédaction en Markdown dans les README et le guide. Outils : Cursor, GitHub. Documentation : Render, Vercel, Auth.js, Upstash.

## Avec qui
Je prépare et rédige cette documentation individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Après un début de projet réalisé en partie seul en TypeScript, j'utilise l'assistant IA de Cursor pour structurer le guide, vérifier les réglages des plateformes et diagnostiquer les erreurs de déploiement. Je relis chaque instruction et je sais refaire chaque étape.

## Informations complémentaires
Limite assumée : la prise en compte des variables Upstash par le service Render reste à confirmer dans ses journaux, où un avertissement apparaît tant qu'elles manquent.
