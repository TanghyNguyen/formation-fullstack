# Soutenance CDA — diaporama et fiches orales

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produire le diaporama de soutenance (25 diapositives, notes du présentateur, `.pptx` et `.odp`) et les fiches de préparation de l'oral, à partir des exemples déjà rédigés.

**Architecture:** Un module Python construit un `.pptx` 16:9 à partir d'une liste de diapositives typées (titre, puces, image, code). LibreOffice convertit en `.odp` et en PDF. Les notes sont du texte parlé, au « je ». Les fiches sont du Markdown, une par exemple, plus une fiche IA et une fiche démo.

**Tech Stack:** python-pptx, pytest, LibreOffice headless (`soffice`), venv Python 3.14. Polices : Liberation Sans et Liberation Mono (fournies avec LibreOffice).

## Global Constraints

- 25 diapositives. Exposé visé : 35 minutes. Démonstration : 10 minutes, sur une seule diapositive-script.
- Notes du présentateur sur chaque diapositive, en français, au « je », phrases parlées. Jamais « nous ». Jamais « sans assistance » ni une liste de fichiers « codés seul ».
- Formulation IA autorisée, et seulement celle-ci : au début du projet, en partie seul en TypeScript ; ensuite l'assistant IA de Cursor comme outil (génération, revue, diagnostic) ; le candidat relit, teste et sait expliquer.
- Aucun fait inventé. Interdit de présenter comme fait : les maquettes PNG (elles ne sont pas dessinées), la baseline Neon exécutée, les variables Upstash confirmées sur Render, le contrôle X-Forwarded-For depuis deux réseaux, les recettes manuelles R1–R17 jouées, une CI qui bloque le déploiement, un rythme « plusieurs fois par jour », un chiffre d'exécutions CI.
- Railway n'est plus l'hébergeur. On peut dire qu'il a été remplacé par Render le 6 décembre 2026, sans inventer la raison.
- Pas de donnée personnelle dans Git. Le nom affiché vient de `docs/dossier-pro/candidat.local.json` (`prenom`, `nom_usage`) s'il existe, sinon le titre affiche « Candidat ». Ne jamais écrire l'adresse ou l'e-mail.
- Chiffres stables autorisés : 22 gammes, 8 user stories, 65 tests pytest, 34 tests Vitest, tempo 40–200, accords de progression 3–8, nom de preset 1–80 caractères, 17 recettes décrites. Dates : projet le 15 mai 2026, CI le 18 juillet 2026, formation du 9 février au 18 décembre 2026, organisme C2RT.
- Le métier n'est pas dans MongoDB. Redis sert de cache et de quota.
- Écart assumé : les accords d'une progression sont un JSON (1re forme normale). Le dire avant qu'on le demande.
- Sorties dans `docs/soutenance/dist/` (déjà ignoré par la règle `dist/` du `.gitignore`).
- Ne pas lancer de commande Prisma/Neon qui écrit (migrate, db push).
- Commits conventionnels, push sur `main`.

## File map

- `docs/soutenance/outils/requirements.txt` — python-pptx, pytest, pypdf, pypdfium2, pillow.
- `docs/soutenance/outils/theme.py` — couleurs, polices, formats.
- `docs/soutenance/outils/deck.py` — construction du `.pptx` et lecture du nom.
- `docs/soutenance/outils/contenu.py` — les 25 diapositives.
- `docs/soutenance/outils/build_deck.py` — CLI : pptx, puis odp et pdf.
- `docs/soutenance/outils/tests/test_deck.py` — structure, notes, faits interdits.
- `docs/soutenance/fiches/*.md` — préparation orale.
- `docs/soutenance/README.md` — comment régénérer et quoi répéter.

---

### Task 1: Moteur du diaporama

**Files:**
- Create: `docs/soutenance/outils/requirements.txt`
- Create: `docs/soutenance/outils/theme.py`
- Create: `docs/soutenance/outils/deck.py`
- Create: `docs/soutenance/outils/contenu.py` (2 diapositives de calage seulement)
- Create: `docs/soutenance/outils/tests/test_deck.py`
- Create: `docs/soutenance/outils/pytest.ini`

**Interfaces:**
- Produces: `Slide`, `build_pptx(slides, dest, candidat_path) -> Path`, `candidate_label(path) -> str`.

- [ ] **Step 1: venv et test qui échoue**

Créer le venv avec `python3.14 -m venv .venv` dans `docs/soutenance/outils`, puis installer `python-pptx pytest`. Écrire le test, le lancer, le voir échouer sur l'import.

```python
def test_candidate_label_without_file(tmp_path):
    assert candidate_label(tmp_path / "absent.json") == "Candidat"

def test_candidate_label_reads_local_json(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"prenom": "Ada", "nom_usage": "Lovelace"}', encoding="utf-8")
    assert candidate_label(p) == "Ada Lovelace"

def test_build_pptx_writes_notes_and_dark_slide(tmp_path):
    dest = tmp_path / "deck.pptx"
    build_pptx([Slide(kind="title", kicker="C2RT", title="Guitar App",
                      subtitle="Soutenance CDA", notes="Bonjour, je présente Guitar App.")], dest, None)
    from pptx import Presentation
    prs = Presentation(dest)
    assert len(prs.slides) == 1
    assert "Guitar App" in prs.slides[0].notes_slide.notes_text_frame.text
    assert prs.slide_width > prs.slide_height
```

- [ ] **Step 2: implémenter**

`theme.py` : fond `12100E`, panneau `1C1915`, texte `E8E4DC`, atténué `9A948A`, accent `E8A54B`. Police `Liberation Sans`, mono `Liberation Mono`. Diapositive 13,333 × 7,5 pouces.

`deck.py` :

- `Slide` : `kind` (`title`, `bullets`, `split`, `code`, `steps`, `close`), `title`, `kicker=""`, `subtitle=""`, `bullets=()`, `notes=""`, `image=None` (chemin relatif à la racine du dépôt), `code=""`, `caption=""`.
- `candidate_label` : JSON absent, illisible ou noms vides → `Candidat`. Sinon `prenom` + espace + `nom_usage`, sans espace de trop.
- `build_pptx` : mise en page vierge (layout 6). Bandeau accent de 8 px en haut. Titre en 32 pt (44 pt pour `title` et `close`). Puces en 20 pt, max 8, interligne confortable. `split` : texte à gauche (7,2 pouces), image à droite (5,2 pouces) en conservant le ratio, sans dépasser le cadre. `code` : zone mono 16 pt, fond panneau. `steps` : puces numérotées. Pied : « Soutenance CDA — Guitar App » à gauche, numéro à droite, en 12 pt atténué. Notes écrites telles quelles. Image introuvable → `FileNotFoundError` avec le chemin.

- [ ] **Step 3: tests verts, commit**

```bash
git add docs/soutenance
git commit -m "feat(soutenance): add slide deck builder"
git push
```

---

### Task 2: Les 25 diapositives et les notes

**Files:**
- Modify: `docs/soutenance/outils/contenu.py`
- Modify: `docs/soutenance/outils/tests/test_deck.py`
- Create: `docs/soutenance/outils/build_deck.py`

**Interfaces:**
- Consumes: `Slide`, `build_pptx`, `candidate_label`.
- Produces: `SLIDES: tuple[Slide, ...]` de longueur 25. `main()` écrit `docs/soutenance/dist/soutenance-cda.pptx`.

- [ ] **Step 1: tests de contenu (échouent tant que SLIDES n'a pas 25 entrées)**

```python
FORBIDDEN = ("sans assistance", "33 exécutions", "plusieurs fois par jour",
             "j'utilise MongoDB", "hébergée sur Railway", "voici mes maquettes",
             "bloque le déploiement")
REQUIRED = ("C2RT", "CAGED", "première forme normale", "X-Forwarded-For",
            "65", "34", "Groq", "ne bloque pas")

def test_twenty_five_slides_with_spoken_notes():
    assert len(SLIDES) == 25
    blob = "\n".join(s.title + s.notes + " ".join(s.bullets) for s in SLIDES)
    for word in FORBIDDEN:
        assert word not in blob
    for word in REQUIRED:
        assert word in blob
    assert all(len(s.notes) >= 280 for s in SLIDES)
    assert SLIDES[0].kind == "title" and SLIDES[-1].kind == "close"
    assert any(s.image and s.image.endswith("architecture.png") for s in SLIDES)
    assert any(s.image and s.image.endswith("mcd.png") for s in SLIDES)
    assert any(s.image and s.image.endswith("capture-accords.png") for s in SLIDES)
```

- [ ] **Step 2: écrire `contenu.py`**

Reprendre exactement les textes ci-dessous. Les notes sont le texte parlé (le candidat peut les raccourcir à l'oral). Vérifier que chaque fichier cité existe avant de le nommer dans une puce. Les extraits de code sont réels : les recopier depuis les fichiers, ne pas les réécrire.

Images, chemins relatifs à la racine du dépôt :
- `docs/dossier-pro/conception/capture-accords.png`
- `docs/dossier-pro/conception/architecture.png`
- `docs/dossier-pro/conception/mcd.png`

**1. title** — kicker `Concepteur Développeur d'Applications`. title `Guitar App`. subtitle `Soutenance · C2RT · parcours de formation · 2026`.
Notes : « Bonjour. Je suis candidat au titre de concepteur développeur d'applications, au C2RT. Je vais vous présenter Guitar App, l'application que j'ai conçue et développée pendant la formation, entre février et décembre 2026. L'exposé dure environ trente-cinq minutes. Je ferai ensuite une démonstration d'environ dix minutes sur l'application déployée. Posez vos questions quand vous voulez : je préfère ouvrir le fichier plutôt que de répondre de mémoire. »

**2. bullets** — title `Fil de la soutenance`.
Puces : `1. Le besoin et les écrans` / `2. L'architecture et la base de données` / `3. Les fonctionnalités, dont la recommandation par IA` / `4. La sécurité, les tests, le déploiement` / `5. Démonstration, puis le bilan`.
Notes : « Je suis le fil des trois activités du référentiel. D'abord ce que l'application doit faire et pour qui. Ensuite comment elle est découpée et comment les données sont modélisées. Puis les fonctionnalités que j'ai réellement codées. La sécurité n'a pas de chapitre isolé dans mon dossier : je la montre ici, avec les tests et la mise en production. La démonstration reprend les vrais écrans. Je termine par ce qui reste à faire, et je le présenterai comme des prochaines étapes, pas comme du travail déjà fait. »

**3. bullets** — title `Le cadre`.
Puces : `Formation au C2RT, du 9 février au 18 décembre 2026` / `Projet individuel, suivi par les formateurs` / `Dépôt unique : front Next.js et API Python, depuis le 15 mai 2026` / `Au début, en partie seul en TypeScript` / `Ensuite, l'assistant IA de Cursor comme outil : je relis, je teste, je sais expliquer`.
Notes : « Le dépôt s'appelle formation-fullstack. Le premier commit du front date du 15 mai. Je travaille seul, avec le suivi des formateurs du centre. Au début du projet, je code en partie seul en TypeScript. Ensuite, j'utilise l'assistant IA de Cursor pour proposer du code, relire et diagnostiquer. Ce n'est pas lui qui valide. Chaque modification, je la relis, je la fais passer par les tests, et je peux l'expliquer ligne à ligne. Si vous ouvrez un fichier au hasard, je dois pouvoir le faire. »

**4. bullets** — title `Le besoin`.
Puces : `Voir une gamme et un accord sur le manche, et entendre une progression` / `Persona : Léa, guitariste intermédiaire, ordinateur ou tablette` / `La consultation est ouverte ; le compte Google ne sert qu'à enregistrer` / `Budget nul : Neon, Vercel et Render sur leurs offres gratuites` / `Cible fixée en juin dans PLAN.md ; analyse écrite dans besoins.md`.
Notes : « L'usage est simple : choisir une fondamentale, voir les notes, entendre une suite d'accords, garder le réglage. Léa est le persona écrit dans besoins.md : elle joue depuis deux ans, elle connaît les accords ouverts, elle ne sait pas déplacer une gamme sur le manche. Elle travaille souvent avec un métronome. Je ne lui demande un compte que pour enregistrer un preset. Le budget est nul, donc j'ai choisi des hébergements gratuits, et je connais leurs limites. La cible du projet est dans PLAN.md depuis juin. Le document d'analyse, lui, est écrit en fin de projet : je ne dirai pas qu'il a précédé le code. »

**5. bullets** — title `Huit histoires utilisateur, toutes livrées`.
Puces : `US1 — 22 gammes sur le manche, couleurs par degré` / `US2 — formes CAGED, diagramme synchronisé avec le manche` / `US3 — accords diatoniques et chiffres romains` / `US4 — progressions proposées par une IA, avec repli sans IA` / `US5 — lecteur : tempo 40 à 200, métronome, volumes séparés` / `US6 presets, US7 interface FR/EN, US8 thème clair ou sombre`.
Notes : « Les huit histoires sont dans besoins.md, avec leurs critères d'acceptation. Elles correspondent à des écrans qui existent. Pour la démonstration j'en retiendrai trois : le manche, la recommandation, le lecteur. Deux chiffres que vous pouvez vérifier : vingt-deux gammes, et un tempo borné entre 40 et 200. La progression demandée à l'IA compte de trois à huit accords. Le français et l'anglais, comme le thème, sont mémorisés dans le navigateur. »

**6. split** — title `L'application livrée`. image `capture-accords.png`.
Puces : `Page Accords : lecteur, formes, diagramme` / `Le manche défile horizontalement depuis juin : il est plus large que le téléphone` / `Les maquettes fil de fer sont décrites dans besoins.md` / `Elles restent à dessiner et à exporter` / `Clavier, focus visible, deux thèmes`.
Notes : « La capture à droite est la page Accords réelle, pas une maquette. En juin, j'ai fait défiler le manche horizontalement, dans FretBoard et dans le manche CAGED, parce qu'il ne tient pas sur un écran de téléphone. besoins.md décrit trois maquettes fil de fer : Gammes et Accords sur ordinateur, Gammes sur mobile. Elles ne sont pas encore dessinées. Je les exporterai et je les confronterai à ces écrans. Je ne les montre pas aujourd'hui comme un travail fini. L'interface se parcourt au clavier, et le focus de la navigation est visible. »

**7. split** — title `Quatre blocs`. image `architecture.png`.
Puces : `Next.js 16 sur Vercel : pages, actions serveur, sessions` / `FastAPI sur Render : gammes, CAGED, harmonisation, recommandation` / `Neon : PostgreSQL, comptes et presets` / `Upstash Redis : cache 24 h et quota, pas les données utilisateur` / `Si Redis ne répond pas, l'API continue et journalise un avertissement`.
Notes : « Le navigateur ne parle qu'au front. Le front appelle l'API pour le métier musical, et Neon pour les comptes et les presets. Redis ne contient pas les presets. Il garde une progression déjà demandée pendant vingt-quatre heures, et il compte les appels au modèle. Si Redis est absent ou en erreur, la recommandation fonctionne quand même : l'échec est un avertissement dans les journaux, pas une panne pour l'utilisateur. Le dessin est conception/architecture.png. Les variables Upstash sont lues dans l'environnement de l'API. Qu'elles soient posées sur Render, je le vérifierai dans le tableau de bord avant l'examen. »

**8. bullets** — title `Pourquoi ces outils`.
Puces : `Next.js 16 : le front et les actions serveur au même endroit` / `Sa documentation publique est en retard : je lis celle du paquet, dans node_modules/next/dist/docs` / `FastAPI : les règles musicales sont testables, hors du navigateur` / `Prisma 7 : un schéma, un client, des migrations` / `Redis pour le cache et le quota. Le métier reste relationnel : pas de MongoDB`.
Notes : « J'ai besoin d'un rendu serveur et de sessions, donc Next.js. La version 16 ne se comporte pas comme les tutoriels : cookies() est asynchrone, il faut l'attendre. Cette règle est dans AGENTS.md depuis le premier commit, et je l'ai apprise en lisant la documentation livrée avec le paquet, pas un article au hasard. L'API Python porte les règles musicales. Le front les affiche, il ne les réécrit pas. Pour les données utilisateur, le modèle est relationnel : un utilisateur possède des presets. Redis ne remplace pas cette base. Il couvre uniquement le cache et le quota. »

**9. split** — title `MCD, au sens Merise`. image `mcd.png`.
Puces : `Entités : utilisateur, compte, session, jeton, preset` / `Association « possède » : un utilisateur, plusieurs presets` / `Un preset appartient à un seul utilisateur` / `Pas de clé étrangère et pas de type SQL sur ce schéma` / `Comptes, sessions et jetons : imposés par Auth.js`.
Notes : « Ce dessin est conceptuel. J'y mets des entités, une association et des cardinalités. Je n'y mets pas les clés étrangères : elles appartiennent au modèle logique, à la diapositive suivante. Côté utilisateur la cardinalité est un-à-plusieurs. Côté preset, elle est un-à-un : un preset a exactement un propriétaire. Les entités compte, session et jeton ne viennent pas de mon métier. Auth.js les impose pour la connexion Google. Si on me demande la différence avec le schéma Prisma, je réponds : Prisma, c'est le physique. »

**10. bullets** — title `Du MLD à Prisma`.
Puces : `Relation Preset : la clé étrangère user_id est du côté (1,1)` / `Les accords sont un JSON : écart assumé à la première forme normale` / `Une progression est lue et écrite en bloc, et Zod refuse un contenu invalide` / `ON DELETE CASCADE est dans la migration SQL, pas dans le MCD` / `Baseline 0_init : procédure documentée. Exécution en production : prochaine étape`.
Notes : « Le modèle logique nomme des relations, plus des tables. La clé étrangère apparaît ici. Le champ accords est un document JSON. Une progression n'est jamais lue accord par accord : l'écran l'écrit et la relit entière, et Zod contrôle le nom, la longueur et la forme. C'est un écart assumé à la première forme normale. Je le dis moi-même. La cascade à la suppression est une règle du moteur : elle est dans la migration SQL générée. Dernier point, et il n'est pas fait : la base de production a été créée avant l'historique des migrations. La procédure est de marquer la migration initiale comme déjà appliquée, d'abord sur une branche de test, puis en production. Tant que ce n'est pas fait, je ne lance pas migrate deploy : il tenterait de recréer des tables qui existent. »

**11. bullets** — title `Le manche`.
Puces : `Un clic sur une case choisit la fondamentale` / `22 gammes, notes colorées par degré, avec une légende` / `Composants : FretBoard.tsx et FretCell.tsx` / `Les couleurs viennent de lib/degrees.ts` / `Le front affiche ; les notes autorisées viennent de la même logique que l'API`.
Notes : « C'est l'écran que l'utilisateur voit en premier. Je clique une case, elle devient la fondamentale, et les degrés se colorent. La légende permet de lire la couleur sans deviner. Il y a vingt-deux gammes, le même nombre que dans l'API. Je peux ouvrir FretBoard.tsx et montrer le gestionnaire de clic. Le défilement horizontal, déjà évoqué, est le choix d'interface : je n'ai pas rétréci les cases au point de les rendre inutilisables au doigt. »

**12. bullets** — title `Les formes CAGED`.
Puces : `Cinq formes : C, A, G, E, D` / `Jusqu'à cinq : certains types d'accords n'ont pas les cinq formes` / `Le diagramme SVG et le manche montrent la même forme` / `Côté écran : CagedFretboard.tsx et ChordDiagram.tsx` / `Côté métier : caged.py, couvert par test_caged.py`.
Notes : « CAGED sert à jouer le même accord à plusieurs endroits du manche. L'utilisateur choisit la fondamentale et le type. L'API renvoie les formes disponibles, et les deux vues restent synchronisées : si je change de forme, le diagramme et le manche changent ensemble. Je dis « jusqu'à cinq », pas « cinq ». Un type d'accord peut n'avoir que certaines formes, et le code ne les invente pas. Le test pytest fixe la liste attendue pour une fondamentale donnée. »

**13. bullets** — title `Harmoniser une gamme`.
Puces : `Sept accords et des chiffres romains pour les gammes de sept notes` / `Pentatonique et blues : l'harmonisation classique ne s'applique pas telle quelle` / `Le module harmonize.py adapte le résultat` / `Testé dans test_harmonize.py` / `Le front affiche la réponse, il ne recalcule pas les degrés`.
Notes : « Sur une gamme majeure, j'empile des tierces et j'obtiens les sept accords diatoniques, avec les degrés en chiffres romains. Sur une pentatonique ou un blues, cette construction donnerait des accords faux. Le module choisit une harmonisation adaptée, et le test vérifie les deux cas. Je peux ouvrir harmonize.py et montrer le branchement. L'intérêt du découpage : si la règle musicale est fausse, le test pytest échoue, pas un écran. »

**14. code** — title `L'IA propose, le code décide`. caption `recommend_ai.py — une réponse dans la mauvaise tonalité est transposée, puis revérifiée`.
Code : recopier `_transpose_chords` et les lignes de calcul de `delta` dans `_align_progressions_to_root` (fichier `semaine-03-guitar-api/recommend_ai.py`). Au plus 12 lignes.
Notes : « Groq propose des progressions. Avant de les afficher, je contrôle le nombre d'accords, entre trois et huit, et je vérifie que chaque note est dans la gamme. Un modèle m'a renvoyé une suite en Do alors que la tonique demandée était une autre. Le correctif est à l'écran : je mesure l'écart de hauteur et je transpose, modulo douze, puis je revérifie que le résultat est bien dans la gamme. Un test rejoue ce cas. Si le fournisseur ne répond pas, un générateur par règles prend le relais. Le cache de vingt-quatre heures évite de rappeler le modèle pour la même demande. La clé d'API n'est pas dans le dépôt. »

**15. bullets** — title `S'entraîner avec le lecteur`.
Puces : `Lecture, boucle, tempo de 40 à 200` / `Temps par accord, métronome avec accent sur le premier temps` / `Deux volumes : les accords et le clic` / `Son synthétisé dans le navigateur, Web Audio, lib/chord-audio.ts` / `Bug corrigé : une lecture périmée écrasait le temps par accord. Test : playback-prefs.test.ts`.
Notes : « Le lecteur sert à répéter une progression en rythme. Il n'y a pas de fichier audio : les notes sont synthétisées dans le navigateur. Les réglages sont gardés dans le navigateur, et le composant les lit via useSyncExternalStore, pour que l'affichage reste d'accord avec la valeur stockée. Le bug : au lancement de la lecture, une ancienne valeur de temps par accord remplaçait celle que l'utilisateur venait de choisir. Je corrige la lecture des préférences. Dix tests Vitest couvrent ce module. Après le bouton Lire, la page recentre le lecteur, pour qu'il ne parte pas hors de l'écran. »

**16. code** — title `Un utilisateur ne supprime que ses presets`. caption `app/actions/presets.ts — le filtre porte sur l'identifiant ET sur l'utilisateur de la session`.
Code : recopier `deletePreset` (de `export async function` jusqu'au `deleteMany` inclus), au plus 12 lignes.
Notes : « La consultation est publique. Créer ou supprimer un preset exige une session Auth.js, ouverte avec Google. requireUserId refuse l'action s'il n'y a pas d'identifiant de session. La suppression ne cherche pas l'identifiant seul. Le filtre contient l'identifiant du preset et l'identifiant de l'utilisateur connecté. Deviner un identifiant ne suffit donc pas. Le formulaire est validé par Zod : le nom fait entre un et quatre-vingts caractères, une progression entre un et seize accords, et les messages d'erreur sont en français. Côté affichage, React échappe le texte. Je n'utilise pas dangerouslySetInnerHTML. »

**17. bullets** — title `Protéger l'API et la clé du modèle`.
Puces : `CORS limité aux origines du front, méthodes GET et POST` / `Secrets uniquement dans les variables d'environnement` / `Le quota s'applique à l'appel au modèle, pas à une réponse déjà en cache` / `X-Forwarded-For : je lis la dernière entrée, pas la première` / `Hypothèse d'un seul proxy de confiance, écrite dans securite.md, pas encore vérifiée depuis deux réseaux` / `Aucune requête SQL écrite à la main : Prisma paramètre`.
Notes : « La première valeur de X-Forwarded-For est choisie par le client. S'en servir pour le quota permet de le contourner. Je prends la dernière entrée, celle que le proxy est censé ajouter. Cela n'est juste que s'il n'y a qu'un seul proxy de confiance. C'est une hypothèse, elle est écrite dans securite.md, et je ne l'ai pas encore contrôlée en production depuis deux réseaux. Je le dirai ainsi, sans la transformer en fait acquis. Le quota ne compte pas les réponses servies depuis le cache : sinon un utilisateur à court de quota ne verrait même plus ce qui est déjà calculé. Il n'y a pas de SQL concaténé dans l'application. »

**18. bullets** — title `Quatre niveaux de tests`.
Puces : `65 tests pytest : gammes, CAGED, harmonisation, repli, quota` / `34 tests Vitest, dont 10 sur les préférences de lecture` / `Playwright ouvre le navigateur : exécuté en local, pas encore dans la CI` / `La route de recommandation est appelée avec le client de test de FastAPI` / `17 recettes manuelles décrites. Leur exécution et les résultats notés : à faire`.
Notes : « Les règles musicales sont testées près du code, un fichier pytest par module métier. Le front a trente-quatre tests Vitest. Playwright joue un parcours dans le navigateur ; la dernière exécution locale passe, et je ne l'ai pas encore ajoutée à GitHub Actions, parce qu'elle demande un serveur et un navigateur dans la CI. Le cahier de recettes décrit dix-sept scénarios. Je ne dirai pas que je les ai tous joués à la main. C'est la vérification qui reste, et j'y noterai le résultat obtenu, pas seulement le résultat attendu. »

**19. bullets** — title `L'intégration continue contrôle, elle ne bloque pas`.
Puces : `GitHub Actions, en place depuis le 18 juillet 2026` / `Node 22, pnpm 10, Python 3.12, dépendances figées par le lockfile` / `À chaque push : types, lint et tests, sur le front et sur l'API` / `Vercel et Render déploient sans attendre ce résultat` / `Faire attendre le déploiement : prochaine étape, pas l'état actuel`.
Notes : « La CI reconstruit l'environnement à chaque push. Le lockfile figé évite qu'elle installe autre chose que ma machine. Une base factice suffit aux tests du front, la vraie base Neon n'est pas contactée. Le point important : aujourd'hui, une CI rouge n'empêche pas Vercel ni Render de déployer. Ils sont reliés au dépôt, pas à GitHub Actions. Je ne dirai donc pas que chaque modification passe les contrôles avant d'atteindre la production. Brancher le déploiement sur le succès de la CI est la suite logique, et elle n'est pas faite. »

**20. bullets** — title `Deux hébergements, aucun secret dans Git`.
Puces : `Front sur Vercel, dossier semaine-02-guitar-app` / `API sur Render, dossier semaine-03-guitar-api, contrôle par /health` / `Un .env.example de chaque côté, avec des valeurs factices` / `Docker et fly.toml : conditionnement préparé en novembre, non utilisé en production` / `La présence des variables Upstash sur Render : à confirmer dans le tableau de bord`.
Notes : « Le guide de déploiement est dans le README de l'API : les variables, la route /health, et un tableau de dépannage. Les secrets sont séparés. La base et la connexion Google vivent côté front. La clé Groq et Redis vivent côté API. Rien de tout cela n'est versionné : seul le fichier d'exemple l'est. En novembre j'ai préparé un Dockerfile et un fly.toml. Je ne m'en sers pas. La production de l'API est Render. Je ne montrerai pas ces fichiers comme l'hébergement actuel. »

**21. bullets** — title `Livrer par petites étapes`.
Puces : `Des plans par phase, avec un palier déployable` / `Le 6 décembre 2026, Railway est remplacé par Render dans la configuration et les guides` / `Je ne déduis pas la raison du changement : le dépôt ne la dit pas` / `Les journaux d'uvicorn et de Render enregistrent des adresses IP` / `Le CORS autorise les prévisualisations Vercel`.
Notes : « Je découpe le travail dans des plans, et un palier est quelque chose que je peux déployer, pas une branche qui vit des semaines. L'API a d'abord été documentée pour Railway. Le 6 décembre, les guides et la configuration passent à Render. Si on me demande pourquoi, je réponds que le dépôt enregistre le changement d'hébergeur et les réglages qui vont avec, pas le motif. Autre point d'honnêteté : les journaux de l'API contiennent des adresses IP. Je ne présente pas le service comme s'il ne voyait pas le réseau. »

**22. steps** — title `Démonstration, environ 10 minutes`.
Puces : `Gammes : une fondamentale, une gamme, les couleurs ; réduire la fenêtre pour le défilement` / `Accords : une forme CAGED, le diagramme suit` / `Recommandation : lancer une proposition ; si l'IA ne répond pas, montrer le repli et le dire` / `Lecteur : tempo, temps par accord, métronome, boucle` / `Preset seulement si la session Google est déjà ouverte ; sinon montrer deletePreset` / `Garder deux minutes de marge`.
Notes : « Je fais la démonstration sur la version déployée. L'ordre est fixe, pour ne pas chercher. Si le réseau ou Groq échoue, ce n'est pas un incident : le repli par règles est une fonctionnalité, et je le dis pendant que je l'utilise. Je ne tente pas une connexion Google en direct si la session n'est pas prête. Dans ce cas je reviens à la diapositive du deleteMany et je montre le filtre. Je ne visite pas les pages d'administration des hébergeurs pendant la démo. Dix minutes, je m'arrête même s'il reste un écran. »

**23. bullets** — title `Ce qui m'a arrêté, et comment j'en suis sorti`.
Puces : `Next.js 16 : cookies() s'attend, la doc du paquet fait foi` / `Lecteur : préférence écrasée, corrigée, couverte par un test` / `IA : mauvaise tonalité, transposition, puis test` / `Quota : la première adresse IP ne fait pas foi` / `Délai : shadcn/ui est reporté, et le report est écrit dans PLAN.md`.
Notes : « Je n'ai pas le temps de raconter les cinq. J'en choisis deux si on me laisse choisir. La tonalité, parce qu'elle montre que je ne fais pas confiance à la sortie du modèle : je la corrige et je la reteste. Le quota, parce qu'il montre que je me méfie d'un en-tête que le client peut fabriquer. Le report de la bibliothèque d'interface montre autre chose : sous contrainte de temps, je coupe une tâche, et je l'écris dans le plan plutôt que de la laisser à moitié. Les trois autres restent disponibles si vous les ouvrez. »

**24. bullets** — title `Prochaines étapes, dans l'ordre`.
Puces : `Marquer la migration initiale sur une branche Neon de test, contrôler, puis la production` / `Vérifier les variables Upstash et l'en-tête du proxy, depuis deux réseaux` / `Jouer les recettes manuelles et noter le résultat obtenu` / `Dessiner les maquettes et les confronter aux écrans livrés` / `Ne déployer qu'après une CI verte`.
Notes : « Ces cinq points sont déjà écrits dans les documents du dépôt : securite.md, besoins.md, le cahier de recettes, le guide de la base. Ce ne sont pas des découvertes de la veille. L'ordre compte. D'abord ce qui protège la production : la baseline, pour ne pas relancer une migration sur des tables existantes, puis les secrets et le proxy. Ensuite les recettes, parce qu'un scénario non joué n'est pas une preuve. Les maquettes formalisent des choix déjà en production. Le lien entre la CI et le déploiement vient en dernier : aujourd'hui, la CI informe, elle ne bloque pas. »

**25. close** — title `Merci. Vos questions.`. subtitle `Je peux ouvrir le code, les tests ou les schémas.`.
Notes : « Je m'arrête. Quand une question arrive, je la reformule en une phrase si elle est large, puis je réponds par un fichier. Si je ne sais pas, je le dis, et je montre l'endroit du dépôt où c'est écrit comme non vérifié. Je n'invente pas un chiffre, un motif ou une date. Les sujets les plus probables sont la première forme normale, la baseline, le proxy, la place de l'IA, et le fait que la CI ne bloque pas le déploiement. »

- [ ] **Step 3: `build_deck.py`**

`main()` résout la racine du dépôt (parents jusqu'à trouver `.git`), lit `docs/dossier-pro/candidat.local.json` s'il existe, appelle `build_pptx`, écrit `docs/soutenance/dist/soutenance-cda.pptx`. Aucune conversion LibreOffice dans cette tâche.

- [ ] **Step 4: pytest vert, commit**

```bash
git add docs/soutenance
git commit -m "feat(soutenance): write the 25 defense slides and speaker notes"
git push
```

---

### Task 3: Conversion LibreOffice et contrôle visuel

**Files:**
- Modify: `docs/soutenance/outils/build_deck.py`
- Create: `docs/soutenance/README.md`

**Interfaces:**
- Consumes: `SLIDES`, `build_pptx`.
- Produces: `dist/soutenance-cda.pptx`, `.odp`, `.pdf`, `dist/slides/slide-XX.png`.

- [ ] **Step 1: convertir**

Après le pptx, appeler LibreOffice avec un profil dédié et un délai de 180 secondes :

```bash
soffice --headless -env:UserInstallation=file:///tmp/lo-soutenance \
  --convert-to odp --outdir docs/soutenance/dist docs/soutenance/dist/soutenance-cda.pptx
soffice --headless -env:UserInstallation=file:///tmp/lo-soutenance \
  --convert-to pdf --outdir docs/soutenance/dist docs/soutenance/dist/soutenance-cda.pptx
```

Rendre chaque page du PDF en PNG (pypdfium2, comme le dossier professionnel). Vérifier que l'`.odp` contient les notes : le fichier `content.xml` de l'archive doit contenir le début de la note de la diapositive 1 (« Bonjour. Je suis candidat »).

- [ ] **Step 2: lire les 25 PNG**

Pour chaque image : le titre n'est pas coupé, les puces ne débordent pas du cadre, l'image (diapositives 6, 7, 9) est lisible et non écrasée, le code (14 et 16) tient dans la zone, le contraste reste suffisant (texte clair sur fond sombre). Corriger la mise en page dans `deck.py`, pas le fond des textes validés en Task 2. Relancer la conversion après chaque correction.

- [ ] **Step 3: README**

`docs/soutenance/README.md`, en français : à quoi sert le dossier ; commande de génération avec python3.14 ; le nom vient de `candidat.local.json` et n'est pas commité ; les trois fichiers de sortie ; consigne de répétition (35 minutes sans la démo, 10 minutes de démo, ne pas prétendre que les prochaines étapes sont faites).

- [ ] **Step 4: commit du code et du README uniquement (pas `dist/`)**

```bash
git add docs/soutenance/outils docs/soutenance/README.md
git commit -m "feat(soutenance): export the defense deck to odp and pdf"
git push
```

---

### Task 4: Fiches de préparation orale

**Files:**
- Create: `docs/soutenance/fiches/at1-1.md` … `at1-4.md`, `at2-1.md` … `at2-4.md`, `at3-1.md` … `at3-3.md`
- Create: `docs/soutenance/fiches/ia.md`
- Create: `docs/soutenance/fiches/demo.md`

Chaque fiche d'exemple tient sur une page à l'impression et suit ce plan :

```markdown
# AT1-1 — Installer et configurer son environnement

## En une phrase
## Questions probables
### …
Réponse en 4 à 6 lignes, au « je », avec le fichier à ouvrir.
## Fichiers à savoir ouvrir
## À ne pas dire
```

Les réponses viennent des exemples `docs/dossier-pro/exemples/` et des diapositives. Même discipline : rien qui ne soit vrai aujourd'hui.

Questions à traiter (une réponse chacune) :

- **at1-1** : Pourquoi lire la doc dans `node_modules` plutôt qu'un tutoriel ? Où sont les secrets ? La CI bloque-t-elle la production ?
- **at1-2** : Comment le son est-il produit ? Que s'est-il passé avec le temps par accord ? Où est le risque XSS ?
- **at1-3** : Comment une réponse de modèle est-elle acceptée ou refusée ? Que se passe-t-il si Groq ne répond pas ? Montrez la transposition.
- **at1-4** : Comment décidez-vous de ce qui est reporté ? Quel usage faites-vous de l'assistant IA, précisément ?
- **at2-1** : Où sont les maquettes ? (Réponse honnête : décrites, pas encore dessinées.) Qui est Léa, et qu'est-ce qui est livré sans compte ?
- **at2-2** : Pourquoi deux hébergeurs ? Que couvre le CORS ? Le quota s'applique-t-il à une réponse en cache ?
- **at2-3** : Quelle est la différence entre votre MCD et votre MLD ? Pourquoi le JSON n'est-il pas en première forme normale ? Où en est la baseline ?
- **at2-4** : Comment empêchez-vous la suppression du preset d'un autre utilisateur ? Redis contient-il des presets ? Est-il confirmé en production ?
- **at3-1** : Pourquoi Playwright n'est-il pas dans la CI ? Quelles recettes avez-vous réellement exécutées ? Quelle route est appelée avec le client de test ?
- **at3-2** : À quoi sert `/health` ? Pourquoi Docker est-il dans le dépôt sans être l'hébergement ? Où un nouveau développeur trouve-t-il les variables ?
- **at3-3** : Une CI rouge empêche-t-elle un déploiement ? Pourquoi Railway n'apparaît plus ? Que contiennent les journaux de l'API ?
- **ia** : ce que l'assistant fait (générer, relire, diagnostiquer), ce que le candidat fait (relire, tester, expliquer), et trois fichiers qu'il doit pouvoir expliquer sans notes : `presets.ts`, `recommend_ai.py`, `.github/workflows/ci.yml`.
- **demo** : le script de la diapositive 22, plus la parade si Groq ou le réseau échoue, et la parade si la session Google n'est pas ouverte.

- [ ] **Step 1: rédiger les 13 fiches**
- [ ] **Step 2: relecture** — chaque « À ne pas dire » reprend un fait interdit des contraintes globales qui concerne cette fiche.
- [ ] **Step 3: commit**

```bash
git add docs/soutenance/fiches
git commit -m "docs(soutenance): add oral preparation sheets"
git push
```

---

## Self-review

- Spec 6.2 : 25 diapositives, les 11 parties (besoin, architecture, données, fonctionnalités, sécurité, tests, déploiement, démo, bilan, questions), notes, pptx puis odp, contrôle par images. Couvert par les tâches 1 à 3.
- Spec 6.3 : une fiche par exemple, questions et fichiers. Couvert par la tâche 4, plus IA et démo.
- Honnêteté : diapositives 6, 7, 10, 17, 18, 19, 20, 24 disent explicitement ce qui n'est pas fait.
- Pas de donnée personnelle versionnée : le nom n'entre dans le pptx généré (ignoré) que si `candidat.local.json` existe.
