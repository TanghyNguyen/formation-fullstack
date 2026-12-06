# Dossier professionnel CDA + soutenance — Design

**Date :** 2026-12-06
**Titre visé :** Concepteur Développeur d'Applications (CDA)
**Projet support :** Guitar App — front `semaine-02-guitar-app` (Next.js) + API `semaine-03-guitar-api` (FastAPI, déjà existante)
**Échéance :** moins de 2 semaines

## 1. Objectif

Produire, à partir du projet Guitar App :

1. Le **dossier professionnel (DP)** pré-rempli à partir du modèle officiel `Dossier professionnel CDA.docx`, ouvrable dans LibreOffice (`.docx` + `.odt` + PDF de contrôle).
2. Le **diaporama de soutenance** (`.odp`, copie `.pptx`) pour une présentation orale d'environ **45 minutes**, avec notes du présentateur.
3. Les **compléments techniques** qui manquent au projet pour couvrir les 11 compétences du référentiel.

Critères de réussite :

- 11 exemples (un par compétence), chacun en 5 rubriques, 3 pages max par exemple.
- DP complet sous 30 pages, structure et textes officiels du modèle inchangés.
- Chaque affirmation du DP renvoie à un élément réel et vérifiable du dépôt.
- Diaporama lisible : aucun texte qui déborde, vérifié par export image.

## 2. Contexte candidat

| Élément | Valeur |
|---|---|
| Organisme | C2RT |
| Formation | du 09/02/2026 au 18/12/2026 |
| Guitar App (front) | développé du 15/05/2026 au 19/11/2026 (53 commits) |
| Guitar API | développée du 15/07/2026 au 19/11/2026 (18 commits) |
| Mode de travail | Seul au début du projet (TypeScript), puis accompagné d'un assistant IA (Cursor) |

**Honnêteté vis-à-vis du jury.** La rubrique « Avec qui avez-vous travaillé ? » indique que le travail est individuel, suivi par les formateurs du C2RT, et que l'assistant IA a servi d'outil de développement (génération, revue de code, diagnostic). Le candidat doit pouvoir expliquer chaque choix à l'oral : la préparation de l'oral inclut une fiche d'explication du code pour chaque exemple.

## 3. Stratégie retenue

**Option 1 — en parallèle.** Les 7 exemples déjà couverts par le projet sont rédigés pendant que les 5 chantiers techniques comblent les manques. Chaque exemple manquant est rédigé dès que son chantier est terminé.

## 4. Chantiers techniques

Ils modifient le projet existant. L'API n'est pas recréée.

### 4.1 Analyse et maquettes (AT2-1)

- Persona : guitariste débutant ou intermédiaire.
- 6 à 8 user stories au format « En tant que… je veux… afin de… », avec critères d'acceptation.
- Wireframes des pages Gammes et Accords (et du lecteur), **réalisés par le candidat** dans Figma ou Excalidraw. Je fournis la trame des écrans à dessiner.
- Livrable : `docs/dossier-pro/conception/besoins.md` + exports PNG des wireframes.

### 4.2 Base de données (AT2-3)

- MCD et MLD (style Merise) des entités `User`, `Account`, `Session`, `VerificationToken`, `Preset`.
- Justification des choix : suppression en cascade, email unique, `chords` en JSON, identifiants `cuid`.
- Passage à `prisma migrate` avec une migration initiale de référence (baseline) versionnée dans Git, sans perte de données sur Neon.
- Livrable : `docs/dossier-pro/conception/bdd.md` + diagramme PNG + dossier `prisma/migrations/`.

### 4.3 Cache Redis dans l'API (AT2-4)

- Nouveau module `semaine-03-guitar-api/cache.py`, client Upstash Redis configuré par variables d'environnement.
- Branché dans `recommend_ai.py` avant l'appel au fournisseur LLM.
- Clé : gamme + fondamentale + nombre d'accords + langue. Durée de vie : 24 h.
- Si Redis est absent ou indisponible, l'API fonctionne sans cache et journalise l'erreur.
- Tests pytest : cache hit, cache miss, Redis indisponible.
- Documentation des nouvelles variables dans `.env.example` et `DEPLOY-GROQ.md`.

### 4.4 Tests front et cahier de recettes (AT3-1)

- Vitest : tests unitaires de `lib/playback-prefs.ts` (normalisation, fusion des préférences) et de `lib/progression-playback.ts`.
- Playwright : un test de bout en bout du parcours Accueil → « Lire » → lecteur visible sur la page Accords.
- Ajout des tests Vitest au job `front` de la CI GitHub Actions.
- Cahier de recettes : scénario, résultat attendu, résultat obtenu, pour les fonctionnalités principales.
- Livrable : `docs/dossier-pro/tests/cahier-recettes.md`.

### 4.5 Passe sécurité (transverse)

- Vérifier que seul le propriétaire d'un preset peut le supprimer (`app/actions/presets.ts`).
- Valider les entrées des server actions avec Zod ; vérifier les modèles Pydantic côté API.
- Limitation du nombre d'appels sur `/recommend/chords`.
- Document de synthèse : mesures appliquées en regard de l'OWASP Top 10 (authentification, injection, exposition de secrets, CORS, configuration).
- Livrable : `docs/dossier-pro/conception/securite.md`.

### 4.6 Schéma d'architecture (AT2-2)

- Navigateur → Vercel (Next.js) → Render (FastAPI) ; Neon (PostgreSQL), Upstash (Redis), Groq (LLM), Google OAuth.
- Livrable : PNG utilisé dans le DP et le diaporama.

## 5. Répartition des 11 exemples

| N° | Compétence | Exemple tiré du projet | Dépend de |
|---|---|---|---|
| AT1-1 | Installer et configurer l'environnement | Monorepo : pnpm et Prisma (front), environnement Python et pytest (API), `.env`, Git | — |
| AT1-2 | Développer des interfaces utilisateur | Manche interactif et lecteur de progressions (préférences, accessibilité, FR/EN) | — |
| AT1-3 | Développer des composants métier | Gammes, formes CAGED et harmonisation diatonique dans l'API | — |
| AT1-4 | Contribuer à la gestion d'un projet | Démarche spec → plan → implémentation, commits conventionnels, découpage en semaines | — |
| AT2-1 | Analyser les besoins et maquetter | User stories, persona, wireframes | 4.1 |
| AT2-2 | Définir l'architecture logicielle | Front, API et services externes, justification des choix | 4.6 |
| AT2-3 | Concevoir une base relationnelle | MCD, MLD, Prisma, migration, Neon | 4.2 |
| AT2-4 | Accès aux données SQL et NoSQL | Server actions Prisma (presets) + cache Redis des progressions IA | 4.3 |
| AT3-1 | Préparer et exécuter les plans de tests | pytest, Vitest, Playwright, cahier de recettes | 4.4 |
| AT3-2 | Préparer et documenter le déploiement | Dockerfile, guide Render + Groq, variables d'environnement | — |
| AT3-3 | Mise en production DevOps | CI GitHub Actions, déploiement continu Vercel et Render, diagnostic de la migration Railway → Render | — |

La sécurité est traitée dans AT1-2, AT1-3, AT2-2, AT2-4 et AT3-3 (pas d'exemple dédié).

Chaque exemple suit les 5 rubriques du modèle : tâches effectuées et conditions, moyens utilisés, avec qui, contexte (C2RT, service, période), informations complémentaires. Rédaction au « je », au présent, vocabulaire professionnel.

Documents illustratifs : 2 maximum par activité-type (par exemple wireframe et capture pour AT1, schéma d'architecture et MCD pour AT2, rapport de CI et cahier de recettes pour AT3).

## 6. Livrables et production

### 6.1 Dossier professionnel

- Source : un Markdown par exemple dans `docs/dossier-pro/exemples/` (ex. `at1-1-environnement.md`), versionné.
- Script `docs/dossier-pro/build_dp.py` (python-docx) : copie le modèle officiel et remplace uniquement les champs « Cliquez ou appuyez ici… » (rubriques, contexte, dates, déclaration sur l'honneur, illustrations). Aucun texte officiel modifié.
- Conversion via `soffice --headless` en `.odt` et en PDF. Contrôle du nombre de pages (< 30).
- Sortie : `docs/dossier-pro/dist/` (ignoré par Git pour les fichiers générés ; le modèle d'origine n'est pas commité s'il contient des données personnelles).
- Les informations personnelles (nom, adresse) restent à saisir par le candidat.

### 6.2 Diaporama de soutenance (45 min)

- Environ 25 diapositives pour environ 35 minutes d'exposé, plus environ 10 minutes de démonstration en direct.
- Plan :
  1. Présentation du candidat et du contexte (2)
  2. Le projet et ses besoins : persona, user stories, maquettes (3)
  3. Architecture en couches (2)
  4. Base de données : MCD, MLD, Prisma (2)
  5. Fonctionnalités et extraits de code : manche, CAGED, harmonisation, IA, lecteur (5)
  6. Sécurité (2)
  7. Tests : pytest, Vitest, Playwright, CI (2)
  8. Déploiement et DevOps (2)
  9. Démonstration (1)
  10. Bilan, difficultés, perspectives (2)
  11. Questions (1)
- Notes du présentateur sur chaque diapositive.
- Générée en `.pptx` (python-pptx) puis convertie en `.odp` avec LibreOffice ; rendu vérifié par export image de chaque diapositive.

### 6.3 Préparation de l'oral

- Fiche par exemple : questions probables du jury et réponses, avec les fichiers de code à savoir expliquer.

## 7. Calendrier

| Jours | Travail |
|---|---|
| J1–J4 | Chantiers 4.1 à 4.6 ; rédaction en parallèle de AT1-1, AT1-2, AT1-3, AT1-4, AT2-2, AT3-2, AT3-3 |
| J5–J6 | Rédaction de AT2-1, AT2-3, AT2-4, AT3-1 ; génération du DP `.docx` / `.odt` / PDF |
| J7–J8 | Diaporama et notes du présentateur ; fiches de préparation de l'oral |
| J9–J10 | Relecture par le candidat, répétitions, corrections |

## 8. Hors périmètre

- Nouvelles fonctionnalités de Guitar App sans lien avec une compétence du référentiel.
- MongoDB (le cache Redis couvre le NoSQL).
- Refonte visuelle de l'application.

## 9. Risques

| Risque | Parade |
|---|---|
| Retard sur un chantier technique | La stratégie en parallèle garantit 7 exemples rédigés quoi qu'il arrive ; un chantier en retard est réduit à son minimum démontrable |
| Migration Prisma sur la base Neon de production | Migration de référence (baseline) sans modification de schéma, testée sur une branche Neon avant la production |
| Le jury questionne l'usage de l'IA | Mention transparente dans le DP et fiches d'explication du code pour l'oral |
| Mise en forme du modèle officiel altérée par le script | Remplacement limité aux champs de saisie ; contrôle visuel du PDF généré |
