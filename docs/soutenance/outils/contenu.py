"""Les 25 diapositives de la soutenance et leurs notes."""

from deck import Slide

SLIDES = (
    Slide(
        kind='title',
        kicker="Concepteur Développeur d'Applications",
        title='Guitar App',
        subtitle='Soutenance · C2RT · parcours de formation · 2026',
        notes="Bonjour. Je suis candidat au titre de concepteur développeur d'applications, au C2RT. Je vais vous présenter Guitar App, l'application que j'ai conçue et développée pendant la formation, entre février et décembre 2026. L'exposé dure environ trente-cinq minutes. Je ferai ensuite une démonstration d'environ dix minutes sur l'application déployée. Posez vos questions quand vous voulez : je préfère ouvrir le fichier plutôt que de répondre de mémoire.",
    ),
    Slide(
        kind='bullets',
        title='Fil de la soutenance',
        bullets=(
            '1. Le besoin et les écrans',
            "2. L'architecture et la base de données",
            '3. Les fonctionnalités, dont la recommandation par IA',
            '4. La sécurité, les tests, le déploiement',
            '5. Démonstration, puis le bilan',
        ),
        notes="Je suis le fil des trois activités du référentiel. D'abord ce que l'application doit faire et pour qui. Ensuite comment elle est découpée et comment les données sont modélisées. Puis les fonctionnalités que j'ai réellement codées. La sécurité n'a pas de chapitre isolé dans mon dossier : je la montre ici, avec les tests et la mise en production. La démonstration reprend les vrais écrans. Je termine par ce qui reste à faire, et je le présenterai comme des prochaines étapes, pas comme du travail déjà fait.",
    ),
    Slide(
        kind='bullets',
        title='Le cadre',
        bullets=(
            'Formation au C2RT, du 9 février au 18 décembre 2026',
            'Projet individuel, suivi par les formateurs',
            'Dépôt unique : front Next.js et API Python, depuis le 15 mai 2026',
            'Au début, en partie seul en TypeScript',
            "Ensuite, l'assistant IA de Cursor comme outil : je relis, je teste, je sais expliquer",
        ),
        notes="Le dépôt s'appelle formation-fullstack. Le premier commit du front date du 15 mai. Je travaille seul, avec le suivi des formateurs du centre. Au début du projet, je code en partie seul en TypeScript. Ensuite, j'utilise l'assistant IA de Cursor pour proposer du code, relire et diagnostiquer. Ce n'est pas lui qui valide. Chaque modification, je la relis, je la fais passer par les tests, et je peux l'expliquer ligne à ligne. Si vous ouvrez un fichier au hasard, je dois pouvoir le faire.",
    ),
    Slide(
        kind='bullets',
        title='Le besoin',
        bullets=(
            'Voir une gamme et un accord sur le manche, et entendre une progression',
            'Persona : Léa, guitariste intermédiaire, ordinateur ou tablette',
            "La consultation est ouverte ; le compte Google ne sert qu'à enregistrer",
            'Budget nul : Neon, Vercel et Render sur leurs offres gratuites',
            'Cible fixée en juin dans PLAN.md ; analyse écrite dans besoins.md',
        ),
        notes="L'usage est simple : choisir une fondamentale, voir les notes, entendre une suite d'accords, garder le réglage. Léa est le persona écrit dans besoins.md : elle joue depuis deux ans, elle connaît les accords ouverts, elle ne sait pas déplacer une gamme sur le manche. Elle travaille souvent avec un métronome. Je ne lui demande un compte que pour enregistrer un preset. Le budget est nul, donc j'ai choisi des hébergements gratuits, et je connais leurs limites. La cible du projet est dans PLAN.md depuis juin. Le document d'analyse, lui, est écrit en fin de projet : je ne dirai pas qu'il a précédé le code.",
    ),
    Slide(
        kind='bullets',
        title='Huit histoires utilisateur, toutes livrées',
        bullets=(
            'US1 — 22 gammes sur le manche, couleurs par degré',
            'US2 — formes CAGED, diagramme synchronisé avec le manche',
            'US3 — accords diatoniques et chiffres romains',
            'US4 — progressions proposées par une IA, avec repli sans IA',
            'US5 — lecteur : tempo 40 à 200, métronome, volumes séparés',
            'US6 presets, US7 interface FR/EN, US8 thème clair ou sombre',
        ),
        notes="Les huit histoires sont dans besoins.md, avec leurs critères d'acceptation. Elles correspondent à des écrans qui existent. Pour la démonstration j'en retiendrai trois : le manche, la recommandation, le lecteur. Deux chiffres que vous pouvez vérifier : vingt-deux gammes, et un tempo borné entre 40 et 200. La progression demandée à l'IA compte de trois à huit accords. Le français et l'anglais, comme le thème, sont mémorisés dans le navigateur.",
    ),
    Slide(
        kind='split',
        title="L'application livrée",
        image='docs/dossier-pro/conception/capture-accords.png',
        bullets=(
            'Page Accords : lecteur, formes, diagramme',
            'Le manche défile horizontalement depuis juin : il est plus large que le téléphone',
            'Les maquettes fil de fer sont décrites dans besoins.md',
            'Elles restent à dessiner et à exporter',
            'Clavier, focus visible, deux thèmes',
        ),
        notes="La capture à droite est la page Accords réelle, pas une maquette. En juin, j'ai fait défiler le manche horizontalement, dans FretBoard et dans le manche CAGED, parce qu'il ne tient pas sur un écran de téléphone. besoins.md décrit trois maquettes fil de fer : Gammes et Accords sur ordinateur, Gammes sur mobile. Elles ne sont pas encore dessinées. Je les exporterai et je les confronterai à ces écrans. Je ne les montre pas aujourd'hui comme un travail fini. L'interface se parcourt au clavier, et le focus de la navigation est visible.",
    ),
    Slide(
        kind='split',
        title='Quatre blocs',
        image='docs/dossier-pro/conception/architecture.png',
        bullets=(
            'Next.js 16 sur Vercel : pages, actions serveur, sessions',
            'FastAPI sur Render : gammes, CAGED, harmonisation, recommandation',
            'Neon : PostgreSQL, comptes et presets',
            'Upstash Redis : cache 24 h et quota, pas les données utilisateur',
            "Si Redis ne répond pas, l'API continue et journalise un avertissement",
        ),
        notes="Le navigateur ne parle qu'au front. Le front appelle l'API pour le métier musical, et Neon pour les comptes et les presets. Redis ne contient pas les presets. Il garde une progression déjà demandée pendant vingt-quatre heures, et il compte les appels au modèle. Si Redis est absent ou en erreur, la recommandation fonctionne quand même : l'échec est un avertissement dans les journaux, pas une panne pour l'utilisateur. Le dessin est conception/architecture.png. Les variables Upstash sont lues dans l'environnement de l'API. Qu'elles soient posées sur Render, je le vérifierai dans le tableau de bord avant l'examen.",
    ),
    Slide(
        kind='bullets',
        title='Pourquoi ces outils',
        bullets=(
            'Next.js 16 : le front et les actions serveur au même endroit',
            'Sa documentation publique est en retard : je lis celle du paquet, dans node_modules/next/dist/docs',
            'FastAPI : les règles musicales sont testables, hors du navigateur',
            'Prisma 7 : un schéma, un client, des migrations',
            'Redis pour le cache et le quota. Le métier reste relationnel : pas de MongoDB',
        ),
        notes="J'ai besoin d'un rendu serveur et de sessions, donc Next.js. La version 16 ne se comporte pas comme les tutoriels : cookies() est asynchrone, il faut l'attendre. Cette règle est dans AGENTS.md depuis le premier commit, et je l'ai apprise en lisant la documentation livrée avec le paquet, pas un article au hasard. L'API Python porte les règles musicales. Le front les affiche, il ne les réécrit pas. Pour les données utilisateur, le modèle est relationnel : un utilisateur possède des presets. Redis ne remplace pas cette base. Il couvre uniquement le cache et le quota.",
    ),
    Slide(
        kind='split',
        title='MCD, au sens Merise',
        image='docs/dossier-pro/conception/mcd.png',
        bullets=(
            'Entités : utilisateur, compte, session, jeton, preset',
            'Association « possède » : un utilisateur, plusieurs presets',
            'Un preset appartient à un seul utilisateur',
            'Pas de clé étrangère et pas de type SQL sur ce schéma',
            'Comptes, sessions et jetons : imposés par Auth.js',
        ),
        notes="Ce dessin est conceptuel. J'y mets des entités, une association et des cardinalités. Je n'y mets pas les clés étrangères : elles appartiennent au modèle logique, à la diapositive suivante. Côté utilisateur la cardinalité est un-à-plusieurs. Côté preset, elle est un-à-un : un preset a exactement un propriétaire. Les entités compte, session et jeton ne viennent pas de mon métier. Auth.js les impose pour la connexion Google. Si on me demande la différence avec le schéma Prisma, je réponds : Prisma, c'est le physique.",
    ),
    Slide(
        kind='bullets',
        title='Du MLD à Prisma',
        bullets=(
            'Relation Preset : la clé étrangère user_id est du côté (1,1)',
            'Les accords sont un JSON : écart assumé à la première forme normale',
            'Une progression est lue et écrite en bloc, et Zod refuse un contenu invalide',
            'ON DELETE CASCADE est dans la migration SQL, pas dans le MCD',
            'Baseline 0_init : procédure documentée. Exécution en production : prochaine étape',
        ),
        notes="Le modèle logique nomme des relations, plus des tables. La clé étrangère apparaît ici. Le champ accords est un document JSON. Une progression n'est jamais lue accord par accord : l'écran l'écrit et la relit entière, et Zod contrôle le nom, la longueur et la forme. C'est un écart assumé à la première forme normale. Je le dis moi-même. La cascade à la suppression est une règle du moteur : elle est dans la migration SQL générée. Dernier point, et il n'est pas fait : la base de production a été créée avant l'historique des migrations. La procédure est de marquer la migration initiale comme déjà appliquée, d'abord sur une branche de test, puis en production. Tant que ce n'est pas fait, je ne lance pas migrate deploy : il tenterait de recréer des tables qui existent.",
    ),
    Slide(
        kind='bullets',
        title='Le manche',
        bullets=(
            'Un clic sur une case choisit la fondamentale',
            '22 gammes, notes colorées par degré, avec une légende',
            'Composants : FretBoard.tsx et FretCell.tsx',
            'Les couleurs viennent de lib/degrees.ts',
            "Le front affiche ; les notes autorisées viennent de la même logique que l'API",
        ),
        notes="C'est l'écran que l'utilisateur voit en premier. Je clique une case, elle devient la fondamentale, et les degrés se colorent. La légende permet de lire la couleur sans deviner. Il y a vingt-deux gammes, le même nombre que dans l'API. Je peux ouvrir FretBoard.tsx et montrer le gestionnaire de clic. Le défilement horizontal, déjà évoqué, est le choix d'interface : je n'ai pas rétréci les cases au point de les rendre inutilisables au doigt.",
    ),
    Slide(
        kind='bullets',
        title='Les formes CAGED',
        bullets=(
            'Cinq formes : C, A, G, E, D',
            "Jusqu'à cinq : certains types d'accords n'ont pas les cinq formes",
            'Le diagramme SVG et le manche montrent la même forme',
            'Côté écran : CagedFretboard.tsx et ChordDiagram.tsx',
            'Côté métier : caged.py, couvert par test_caged.py',
        ),
        notes="CAGED sert à jouer le même accord à plusieurs endroits du manche. L'utilisateur choisit la fondamentale et le type. L'API renvoie les formes disponibles, et les deux vues restent synchronisées : si je change de forme, le diagramme et le manche changent ensemble. Je dis « jusqu'à cinq », pas « cinq ». Un type d'accord peut n'avoir que certaines formes, et le code ne les invente pas. Le test pytest fixe la liste attendue pour une fondamentale donnée.",
    ),
    Slide(
        kind='bullets',
        title='Harmoniser une gamme',
        bullets=(
            'Sept accords et des chiffres romains pour les gammes de sept notes',
            "Pentatonique et blues : l'harmonisation classique ne s'applique pas telle quelle",
            'Le module harmonize.py adapte le résultat',
            'Testé dans test_harmonize.py',
            'Le front affiche la réponse, il ne recalcule pas les degrés',
        ),
        notes="Sur une gamme majeure, j'empile des tierces et j'obtiens les sept accords diatoniques, avec les degrés en chiffres romains. Sur une pentatonique ou un blues, cette construction donnerait des accords faux. Le module choisit une harmonisation adaptée, et le test vérifie les deux cas. Je peux ouvrir harmonize.py et montrer le branchement. L'intérêt du découpage : si la règle musicale est fausse, le test pytest échoue, pas un écran.",
    ),
    Slide(
        kind='code',
        title="L'IA propose, le code décide",
        caption='recommend_ai.py — une réponse dans la mauvaise tonalité est transposée, puis revérifiée',
        code=(
            "def _transpose_chords(chords: list[dict], delta: int) -> list[dict]:\n"
            "    return [\n"
            '        {**chord, "root_pc": (chord["root_pc"] + delta) % 12} for chord in chords\n'
            "    ]\n"
            "\n"
            '        delta = (root_pc - tonic["root_pc"]) % 12\n'
            "        shifted = _transpose_chords(chords, delta)"
        ),
        notes="Groq propose des progressions. Avant de les afficher, je contrôle le nombre d'accords, entre trois et huit, et je vérifie que chaque note est dans la gamme. Un modèle m'a renvoyé une suite en Do alors que la tonique demandée était une autre. Le correctif est à l'écran : je mesure l'écart de hauteur et je transpose, modulo douze, puis je revérifie que le résultat est bien dans la gamme. Un test rejoue ce cas. Si le fournisseur ne répond pas, un générateur par règles prend le relais. Le cache de vingt-quatre heures évite de rappeler le modèle pour la même demande. La clé d'API n'est pas dans le dépôt.",
    ),
    Slide(
        kind='bullets',
        title="S'entraîner avec le lecteur",
        bullets=(
            'Lecture, boucle, tempo de 40 à 200',
            'Temps par accord, métronome avec accent sur le premier temps',
            'Deux volumes : les accords et le clic',
            'Son synthétisé dans le navigateur, Web Audio, lib/chord-audio.ts',
            'Bug corrigé : une lecture périmée écrasait le temps par accord. Test : playback-prefs.test.ts',
        ),
        notes="Le lecteur sert à répéter une progression en rythme. Il n'y a pas de fichier audio : les notes sont synthétisées dans le navigateur. Les réglages sont gardés dans le navigateur, et le composant les lit via useSyncExternalStore, pour que l'affichage reste d'accord avec la valeur stockée. Le bug : au lancement de la lecture, une ancienne valeur de temps par accord remplaçait celle que l'utilisateur venait de choisir. Je corrige la lecture des préférences. Dix tests Vitest couvrent ce module. Après le bouton Lire, la page recentre le lecteur, pour qu'il ne parte pas hors de l'écran.",
    ),
    Slide(
        kind='code',
        title='Un utilisateur ne supprime que ses presets',
        caption="app/actions/presets.ts — le filtre porte sur l'identifiant ET sur l'utilisateur de la session",
        code=(
            "export async function deletePreset(presetId: string) {\n"
            "  const userId = await requireUserId();\n"
            "  const id = parsePresetId(presetId);\n"
            "\n"
            "  // Filtre sur userId : un utilisateur ne peut supprimer que ses propres presets.\n"
            "  await prisma.preset.deleteMany({\n"
            "    where: { id, userId },\n"
            "  });"
        ),
        notes="La consultation est publique. Créer ou supprimer un preset exige une session Auth.js, ouverte avec Google. requireUserId refuse l'action s'il n'y a pas d'identifiant de session. La suppression ne cherche pas l'identifiant seul. Le filtre contient l'identifiant du preset et l'identifiant de l'utilisateur connecté. Deviner un identifiant ne suffit donc pas. Le formulaire est validé par Zod : le nom fait entre un et quatre-vingts caractères, une progression entre un et seize accords, et les messages d'erreur sont en français. Côté affichage, React échappe le texte. Je n'utilise pas dangerouslySetInnerHTML.",
    ),
    Slide(
        kind='bullets',
        title="Protéger l'API et la clé du modèle",
        bullets=(
            'CORS limité aux origines du front, méthodes GET et POST',
            "Secrets uniquement dans les variables d'environnement",
            "Le quota s'applique à l'appel au modèle, pas à une réponse déjà en cache",
            'X-Forwarded-For : je lis la dernière entrée, pas la première',
            "Hypothèse d'un seul proxy de confiance, écrite dans securite.md, pas encore vérifiée depuis deux réseaux",
            'Aucune requête SQL écrite à la main : Prisma paramètre',
        ),
        notes="La première valeur de X-Forwarded-For est choisie par le client. S'en servir pour le quota permet de le contourner. Je prends la dernière entrée, celle que le proxy est censé ajouter. Cela n'est juste que s'il n'y a qu'un seul proxy de confiance. C'est une hypothèse, elle est écrite dans securite.md, et je ne l'ai pas encore contrôlée en production depuis deux réseaux. Je le dirai ainsi, sans la transformer en fait acquis. Le quota ne compte pas les réponses servies depuis le cache : sinon un utilisateur à court de quota ne verrait même plus ce qui est déjà calculé. Il n'y a pas de SQL concaténé dans l'application.",
    ),
    Slide(
        kind='bullets',
        title='Quatre niveaux de tests',
        bullets=(
            '65 tests pytest : gammes, CAGED, harmonisation, repli, quota',
            '34 tests Vitest, dont 10 sur les préférences de lecture',
            'Playwright ouvre le navigateur : exécuté en local, pas encore dans la CI',
            'La route de recommandation est appelée avec le client de test de FastAPI',
            '17 recettes manuelles décrites. Leur exécution et les résultats notés : à faire',
        ),
        notes="Les règles musicales sont testées près du code, un fichier pytest par module métier. Le front a trente-quatre tests Vitest. Playwright joue un parcours dans le navigateur ; la dernière exécution locale passe, et je ne l'ai pas encore ajoutée à GitHub Actions, parce qu'elle demande un serveur et un navigateur dans la CI. Le cahier de recettes décrit dix-sept scénarios. Je ne dirai pas que je les ai tous joués à la main. C'est la vérification qui reste, et j'y noterai le résultat obtenu, pas seulement le résultat attendu.",
    ),
    Slide(
        kind='bullets',
        title="L'intégration continue contrôle, elle ne bloque pas",
        bullets=(
            'GitHub Actions, en place depuis le 18 juillet 2026',
            'Node 22, pnpm 10, Python 3.12, dépendances figées par le lockfile',
            "À chaque push : types, lint et tests, sur le front et sur l'API",
            'Vercel et Render déploient sans attendre ce résultat',
            "Faire attendre le déploiement : prochaine étape, pas l'état actuel",
        ),
        notes="La CI reconstruit l'environnement à chaque push. Le lockfile figé évite qu'elle installe autre chose que ma machine. Une base factice suffit aux tests du front, la vraie base Neon n'est pas contactée. Le point important : aujourd'hui, une CI rouge n'empêche pas Vercel ni Render de déployer. Ils sont reliés au dépôt, pas à GitHub Actions. Je ne dirai donc pas que chaque modification passe les contrôles avant d'atteindre la production. Brancher le déploiement sur le succès de la CI est la suite logique, et elle n'est pas faite.",
    ),
    Slide(
        kind='bullets',
        title='Deux hébergements, aucun secret dans Git',
        bullets=(
            'Front sur Vercel, dossier semaine-02-guitar-app',
            'API sur Render, dossier semaine-03-guitar-api, contrôle par /health',
            'Un .env.example de chaque côté, avec des valeurs factices',
            'Docker et fly.toml : conditionnement préparé en novembre, non utilisé en production',
            'La présence des variables Upstash sur Render : à confirmer dans le tableau de bord',
        ),
        notes="Le guide de déploiement est dans le README de l'API : les variables, la route /health, et un tableau de dépannage. Les secrets sont séparés. La base et la connexion Google vivent côté front. La clé Groq et Redis vivent côté API. Rien de tout cela n'est versionné : seul le fichier d'exemple l'est. En novembre j'ai préparé un Dockerfile et un fly.toml. Je ne m'en sers pas. La production de l'API est Render. Je ne montrerai pas ces fichiers comme l'hébergement actuel.",
    ),
    Slide(
        kind='bullets',
        title='Livrer par petites étapes',
        bullets=(
            'Des plans par phase, avec un palier déployable',
            'Le 6 décembre 2026, Railway est remplacé par Render dans la configuration et les guides',
            'Je ne déduis pas la raison du changement : le dépôt ne la dit pas',
            "Les journaux d'uvicorn et de Render enregistrent des adresses IP",
            'Le CORS autorise les prévisualisations Vercel',
        ),
        notes="Je découpe le travail dans des plans, et un palier est quelque chose que je peux déployer, pas une branche qui vit des semaines. L'API a d'abord été documentée pour Railway. Le 6 décembre, les guides et la configuration passent à Render. Si on me demande pourquoi, je réponds que le dépôt enregistre le changement d'hébergeur et les réglages qui vont avec, pas le motif. Autre point d'honnêteté : les journaux de l'API contiennent des adresses IP. Je ne présente pas le service comme s'il ne voyait pas le réseau.",
    ),
    Slide(
        kind='steps',
        title='Démonstration, environ 10 minutes',
        bullets=(
            'Gammes : une fondamentale, une gamme, les couleurs ; réduire la fenêtre pour le défilement',
            'Accords : une forme CAGED, le diagramme suit',
            "Recommandation : lancer une proposition ; si l'IA ne répond pas, montrer le repli et le dire",
            'Lecteur : tempo, temps par accord, métronome, boucle',
            'Preset seulement si la session Google est déjà ouverte ; sinon montrer deletePreset',
            'Garder deux minutes de marge',
        ),
        notes="Je fais la démonstration sur la version déployée. L'ordre est fixe, pour ne pas chercher. Si le réseau ou Groq échoue, ce n'est pas un incident : le repli par règles est une fonctionnalité, et je le dis pendant que je l'utilise. Je ne tente pas une connexion Google en direct si la session n'est pas prête. Dans ce cas je reviens à la diapositive du deleteMany et je montre le filtre. Je ne visite pas les pages d'administration des hébergeurs pendant la démo. Dix minutes, je m'arrête même s'il reste un écran.",
    ),
    Slide(
        kind='bullets',
        title="Ce qui m'a arrêté, et comment j'en suis sorti",
        bullets=(
            "Next.js 16 : cookies() s'attend, la doc du paquet fait foi",
            'Lecteur : préférence écrasée, corrigée, couverte par un test',
            'IA : mauvaise tonalité, transposition, puis test',
            'Quota : la première adresse IP ne fait pas foi',
            'Délai : shadcn/ui est reporté, et le report est écrit dans PLAN.md',
        ),
        notes="Je n'ai pas le temps de raconter les cinq. J'en choisis deux si on me laisse choisir. La tonalité, parce qu'elle montre que je ne fais pas confiance à la sortie du modèle : je la corrige et je la reteste. Le quota, parce qu'il montre que je me méfie d'un en-tête que le client peut fabriquer. Le report de la bibliothèque d'interface montre autre chose : sous contrainte de temps, je coupe une tâche, et je l'écris dans le plan plutôt que de la laisser à moitié. Les trois autres restent disponibles si vous les ouvrez.",
    ),
    Slide(
        kind='bullets',
        title="Prochaines étapes, dans l'ordre",
        bullets=(
            'Marquer la migration initiale sur une branche Neon de test, contrôler, puis la production',
            "Vérifier les variables Upstash et l'en-tête du proxy, depuis deux réseaux",
            'Jouer les recettes manuelles et noter le résultat obtenu',
            'Dessiner les maquettes et les confronter aux écrans livrés',
            "Ne déployer qu'après une CI verte",
        ),
        notes="Ces cinq points sont déjà écrits dans les documents du dépôt : securite.md, besoins.md, le cahier de recettes, le guide de la base. Ce ne sont pas des découvertes de la veille. L'ordre compte. D'abord ce qui protège la production : la baseline, pour ne pas relancer une migration sur des tables existantes, puis les secrets et le proxy. Ensuite les recettes, parce qu'un scénario non joué n'est pas une preuve. Les maquettes formalisent des choix déjà en production. Le lien entre la CI et le déploiement vient en dernier : aujourd'hui, la CI informe, elle ne bloque pas.",
    ),
    Slide(
        kind='close',
        title='Merci. Vos questions.',
        subtitle='Je peux ouvrir le code, les tests ou les schémas.',
        notes="Je m'arrête. Quand une question arrive, je la reformule en une phrase si elle est large, puis je réponds par un fichier. Si je ne sais pas, je le dis, et je montre l'endroit du dépôt où c'est écrit comme non vérifié. Je n'invente pas un chiffre, un motif ou une date. Les sujets les plus probables sont la première forme normale, la baseline, le proxy, la place de l'IA, et le fait que la CI ne bloque pas le déploiement.",
    ),
)
