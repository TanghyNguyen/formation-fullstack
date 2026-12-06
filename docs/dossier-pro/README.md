# Dossier professionnel CDA

Génération du dossier professionnel (DP) à partir du modèle officiel et des exemples rédigés en Markdown.

## Contenu

- `modele/dossier-professionnel-cda.docx` : modèle officiel vierge (non modifié).
- `exemples/` : les 11 exemples de pratique professionnelle (un fichier par compétence, en-tête YAML : activité, exemple, service, dates).
- `conception/` : besoins, architecture, base de données (MCD, MLD), sécurité, et les images reprises dans le DP (`capture-accords.png`, `architecture.png`, `mcd.png`).
- `tests/cahier-recettes.md` : cahier de recettes cité dans les exemples.
- `dp.json` : titre visé, organisme et documents illustratifs (titre + image).
- `candidat.example.json` : modèle des informations personnelles.
- `outils/` : génération et contrôles (Python, LibreOffice).

## Générer le dossier

Prérequis : Python 3.14 (le `python3` système en 3.9 ne convient pas) et LibreOffice installé (`soffice` dans le `PATH` ou dans `/Applications/LibreOffice.app`).

```bash
cd docs/dossier-pro/outils
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt   # première fois
.venv/bin/python lint_examples.py                                        # règles de rédaction
.venv/bin/python finalize_dp.py --strict --pages                        # .docx, .pdf, .odt dans dist/
.venv/bin/pytest -q                                                      # tests de l'outillage
```

Les fichiers produits sont dans `docs/dossier-pro/dist/` : `dossier-professionnel-cda.docx`, `.pdf` et `.odt`, plus une image par page dans `dist/pages/` (option `--pages`) pour la relecture visuelle. `dist/` n'est pas versionné.

Le script remplit uniquement les champs de saisie du modèle, met à jour les numéros de page du sommaire à partir du PDF et vérifie la pagination (3 pages au plus par exemple, 30 pages au plus au total). `--strict` exige les 11 exemples ; le seul avertissement attendu est « informations personnelles à compléter » tant que `candidat.local.json` n'est pas rempli.

### Informations personnelles

```bash
cp docs/dossier-pro/candidat.example.json docs/dossier-pro/candidat.local.json
```

Renseigner nom de naissance, nom d'usage (facultatif), prénom, adresse, code postal et ville, ville et date de signature (`AAAA-MM-JJ`), puis relancer `finalize_dp.py`. `candidat.local.json` est ignoré par Git : ne jamais le versionner.

## À compléter par le candidat

1. **Informations personnelles et signature** : remplir `candidat.local.json` (voir ci-dessus), relancer la génération, puis ouvrir `dist/dossier-professionnel-cda.odt` dans LibreOffice, insérer la signature dans la déclaration sur l'honneur et exporter en PDF.
2. **Maquettes fil de fer (AT2-1)** : réaliser les 3 maquettes (Gammes ordinateur, Accords ordinateur, Gammes mobile), exporter les PNG dans `conception/maquettes/` et pouvoir nommer à l'oral l'outil utilisé.
3. **Référence des migrations Neon (AT2-3)** : exécuter `prisma migrate resolve --applied 0_init` sur une branche Neon de test, puis sur la production (procédure dans `conception/bdd.md`). Une fois fait, mettre à jour la dernière phrase de la difficulté d'AT2-3 (« l'exécution sur la production reste la prochaine étape »).
4. **Variables Upstash et Groq sur Render (AT2-2, AT3-2)** : vérifier dans le tableau de bord Render que `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` et `GROQ_API_KEY` sont définies, et que l'avertissement `UPSTASH_REDIS_REST_URL/UPSTASH_REDIS_REST_TOKEN not configured` n'apparaît pas dans les journaux au démarrage. Si c'est le cas, retirer la limite assumée d'AT3-2.
5. **En-tête `X-Forwarded-For` (AT2-2)** : faire la vérification en production depuis deux réseaux différents en même temps, par exemple Wi-Fi et partage 4G : l'un doit recevoir HTTP 429 pendant que l'autre reçoit encore HTTP 200 (procédure dans `conception/securite.md`, § « À vérifier en production »).
6. **Recette manuelle (AT3-1)** : exécuter les scénarios du cahier de recettes, en particulier R11 à R14 (dont la procédure à deux comptes Google pour la propriété des presets), puis remplir « Résultat obtenu » et la date dans `tests/cahier-recettes.md`. Mettre ensuite à jour la limite assumée d'AT3-1.
7. **Déploiement automatique (AT3-3)** : confirmer dans les tableaux de bord que chaque push sur `main` déclenche un déploiement Vercel (avec prévisualisations de branches) et indiquer si Render redéploie aussi automatiquement.
8. **Faits à confirmer de vive voix** : le « besoin personnel de guitariste » à l'origine du projet (AT2-1) et le défaut constaté en juillet avec Ollama, qui renvoyait des progressions en Do au lieu de Do dièse (AT1-3, AT3-1).
9. **Reste de Railway** : corriger la mention « prod Railway » dans `semaine-03-guitar-api/PLAN-PHASE-4.md` (ligne 37) ; la production de l'API est sur Render.
10. **Après chaque modification** : relancer `lint_examples.py` puis `finalize_dp.py --strict --pages`, relire les images de `dist/pages/` et rester à 30 pages au plus (2 pages par exemple visées, 3 au maximum).
11. **Relecture finale** : chaque phrase de chaque exemple doit pouvoir être expliquée à l'oral.
