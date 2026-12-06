# Dossier pro CDA — Rédaction et génération du DP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rédiger les 11 exemples de pratique professionnelle du dossier professionnel (DP) CDA à partir de Guitar App et générer le DP (`.docx`, `.odt`, `.pdf`) en remplissant uniquement les champs de saisie du modèle officiel.

**Architecture:** Chaque exemple est un fichier Markdown versionné (`docs/dossier-pro/exemples/`). Un outillage Python (`docs/dossier-pro/outils/`) lit ces fichiers, remplit les contrôles de contenu du modèle officiel avec python-docx (aucun texte officiel modifié), convertit avec LibreOffice en mode headless, recalcule les numéros de page du sommaire à partir des signets du PDF et contrôle la pagination (11 exemples, 3 pages max chacun, 30 pages max au total).

**Tech Stack:** Python 3.14, python-docx 1.2.0, pypdf 7.2.0, pypdfium2 + Pillow (rendu des pages en PNG), pytest ; LibreOffice 26.8 (`/Applications/LibreOffice.app/Contents/MacOS/soffice`).

## Global Constraints

- Spec : `docs/superpowers/specs/2026-12-06-dossier-pro-cda-design.md` (sections 5 et 6.1).
- Modèle officiel : structure et textes inchangés ; seuls les contrôles de contenu (« Cliquez ou appuyez ici… », dates, titres d'illustration, images) sont remplis.
- 11 exemples : AT1-1 à AT1-4, AT2-1 à AT2-4, AT3-1 à AT3-3, chacun en 5 rubriques (1 Tâches, 2 Moyens, 3 Avec qui, 4 Contexte, 5 Informations complémentaires facultatives).
- Pagination : **3 pages max par exemple** (objectif 2), **30 pages max** pour le DP complet. Le modèle vide fait déjà 18 pages.
- Rédaction au « je », au présent, vocabulaire professionnel, phrases complètes ; jamais « nous ».
- Chaque affirmation renvoie à un élément réel et vérifiable du dépôt (fichier, commit, test, document).
- Contexte de chaque exemple : organisme **C2RT** ; période comprise dans la formation (du 09/02/2026 au 18/12/2026).
- « Avec qui » : travail individuel dans le cadre de la formation au C2RT, suivi par les formateurs ; seul au début du projet (TypeScript), puis accompagné d'un assistant IA (Cursor) utilisé comme outil (génération, revue de code, diagnostic) ; le candidat relit, teste et sait expliquer chaque modification.
- La sécurité est traitée dans AT1-2, AT1-3, AT2-2, AT2-4 et AT3-3.
- Les informations personnelles (nom, adresse, signature) ne sont jamais commitées : `docs/dossier-pro/candidat.local.json` est ignoré par Git.
- Sorties générées dans `docs/dossier-pro/dist/` (déjà ignoré par la règle `dist/` du `.gitignore` racine).
- Environnement Python : `docs/dossier-pro/outils/.venv` (ignoré par la règle `.venv/`).
- Commits conventionnels (`feat:`, `test:`, `docs:`), commit puis push sur `main` (pas de PR).

## File map

| Fichier | Responsabilité |
|---|---|
| `docs/dossier-pro/modele/dossier-professionnel-cda.docx` | Copie du modèle officiel vierge (aucune donnée personnelle) |
| `docs/dossier-pro/dp.json` | Titre visé, organisme, illustrations |
| `docs/dossier-pro/candidat.example.json` | Modèle des informations personnelles (copié en `candidat.local.json`) |
| `docs/dossier-pro/outils/requirements.txt` | Dépendances Python de l'outillage |
| `docs/dossier-pro/outils/pytest.ini` | Configuration pytest |
| `docs/dossier-pro/outils/dp_markdown.py` | Lecture d'un exemple Markdown + règles de rédaction (lint) |
| `docs/dossier-pro/outils/lint_examples.py` | CLI de contrôle des exemples |
| `docs/dossier-pro/outils/dp_docx.py` | Repérage et remplissage des contrôles de contenu du modèle |
| `docs/dossier-pro/outils/build_dp.py` | CLI : génère `dist/dossier-professionnel-cda.docx` |
| `docs/dossier-pro/outils/dp_pdf.py` | Conversion LibreOffice, sommaire, contrôles de pagination, rendu PNG |
| `docs/dossier-pro/outils/finalize_dp.py` | CLI : `.docx` + `.pdf` + `.odt` avec sommaire à jour et contrôles |
| `docs/dossier-pro/outils/tests/*.py` | Tests pytest |
| `docs/dossier-pro/exemples/at*-*.md` | Les 11 exemples rédigés |
| `docs/dossier-pro/README.md` | Mode d'emploi de la génération et étapes manuelles |

## Faits établis sur le modèle (vérifiés le 06/12/2026)

- 129 contrôles de contenu (`w:sdt`). Les paragraphes « Activité - Type N » puis « Exemple n° M » ouvrent chaque exemple ; les rubriques 1, 2, 3 et 5 sont suivies d'un contrôle de texte enrichi de niveau bloc (enfant direct de `w:body`) ; la rubrique 4 est un tableau de 3 lignes (organisme, service, période « du … au … » avec 2 contrôles de date au format `dd/MM/yyyy`).
- Dans l'exemple 1, la cellule « service » contient 2 contrôles texte (le premier vide) : on remplit le dernier.
- Les textes d'aide utilisent le style de caractère `Textedelespacerserv` et un surlignage `w:shd` ; le contrôle porte `w:showingPlcHdr`.
- Champs de la page de garde et de la déclaration repérables par leur texte affiché : « Nom de naissance », « Nom d'usage », « Prénom », « Adresse », « Code Postal VILLE », « Intitulé du titre professionnel », « NOM Prénom », « Ville », « date ».
- Section « Document(s) illustrant(s) la pratique professionnelle » : 3 paires (contrôle texte du titre, contrôle image) ; toutes les images d'aide pointent vers `rId8`, aussi utilisé par la signature.
- Le sommaire est un champ `TOC \o "1-3"` de 30 entrées avec des numéros de page figés ; LibreOffice ne le met pas à jour en mode headless.
- Le PDF exporté par LibreOffice contient 30 signets (niveaux 0, 1, 2) dans le même ordre et avec les mêmes titres que les entrées du sommaire ; les 11 signets de niveau 2 sont les compétences (un par exemple).
- Un paragraphe isolé « Concevoir et mettre en place une base de données relationnelle » figure dans le modèle avant « Titres, diplômes… » : il fait partie du modèle et n'est pas modifié.

---

### Task 1: Lecture des exemples Markdown et règles de rédaction

**Files:**
- Create: `docs/dossier-pro/outils/requirements.txt`
- Create: `docs/dossier-pro/outils/pytest.ini`
- Create: `docs/dossier-pro/outils/dp_markdown.py`
- Create: `docs/dossier-pro/outils/lint_examples.py`
- Test: `docs/dossier-pro/outils/tests/test_markdown.py`

**Interfaces:**
- Produces:
  - `Span(text: str, bold: bool = False, code: bool = False)` (dataclass figée)
  - `Block(spans: tuple[Span, ...], bullet: bool = False)` (dataclass figée)
  - `Example(slug: str, activite: int, exemple: int, service: str, du: date, au: date, sections: Mapping[str, tuple[Block, ...]])` ; clés de `sections` : `"taches"`, `"moyens"`, `"avec_qui"`, `"complements"` (cette dernière facultative)
  - `ExampleError(ValueError)`
  - `parse_example(text: str, slug: str) -> Example`
  - `parse_inline(text: str) -> tuple[Span, ...]`
  - `count_words(blocks: Iterable[Block]) -> int`
  - `lint_example(example: Example) -> list[str]`
  - `SECTION_LABELS: dict[str, str]`

Format d'un exemple :

```markdown
---
activite: 1
exemple: 1
service: Formation CDA — projet Guitar App
du: 2026-05-15
au: 2026-07-18
---
## Tâches
Paragraphe au « je »… avec **gras** et `code`.

- Puce une.
- Puce deux.

## Moyens
…

## Avec qui
…

## Informations complémentaires
…
```

- [ ] **Step 1: Créer l'environnement Python**

`docs/dossier-pro/outils/requirements.txt` :

```text
python-docx==1.2.0
pypdf==7.2.0
pypdfium2>=4.30
pillow>=11
pytest>=8
```

`docs/dossier-pro/outils/pytest.ini` :

```ini
[pytest]
testpaths = tests
pythonpath = .
markers =
    soffice: nécessite LibreOffice (conversion headless)
```

Run:

```bash
cd docs/dossier-pro/outils && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt
```

Expected: installation sans erreur.

- [ ] **Step 2: Écrire les tests**

`docs/dossier-pro/outils/tests/test_markdown.py` :

```python
from datetime import date

import pytest

from dp_markdown import (
    Block,
    ExampleError,
    Span,
    count_words,
    lint_example,
    parse_example,
    parse_inline,
)

VALID = """---
activite: 1
exemple: 2
service: Formation CDA — projet Guitar App
du: 2026-05-21
au: 2026-12-06
---
## Tâches
Je développe le **manche interactif**
sur deux lignes.

- Je crée `FretBoard.tsx`.
- Je teste.

## Moyens
React 19.

## Avec qui
Seul.

## Informations complémentaires
Rien.
"""


def test_parse_example_reads_front_matter_and_sections():
    example = parse_example(VALID, "at1-2")

    assert example.slug == "at1-2"
    assert (example.activite, example.exemple) == (1, 2)
    assert example.service == "Formation CDA — projet Guitar App"
    assert example.du == date(2026, 5, 21)
    assert example.au == date(2026, 12, 6)
    assert set(example.sections) == {"taches", "moyens", "avec_qui", "complements"}


def test_parse_example_joins_paragraph_lines_and_keeps_bullets():
    taches = parse_example(VALID, "at1-2").sections["taches"]

    assert taches[0] == Block(
        (Span("Je développe le "), Span("manche interactif", bold=True), Span(" sur deux lignes.")),
    )
    assert taches[1] == Block((Span("Je crée "), Span("FretBoard.tsx", code=True), Span(".")), bullet=True)
    assert taches[2] == Block((Span("Je teste."),), bullet=True)


def test_complements_section_is_optional():
    text = VALID.split("## Informations complémentaires")[0]
    assert "complements" not in parse_example(text, "x").sections


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("## Tâches\nJe.\n", "en-tête --- manquant"),
        (VALID.replace("service: Formation CDA — projet Guitar App\n", ""), "champs manquants service"),
        (VALID.replace("## Moyens", "## Outils"), "section inconnue « Outils »"),
        (VALID.replace("## Avec qui\nSeul.\n", ""), "sections manquantes avec_qui"),
        (VALID.replace("au: 2026-12-06", "au: 2026-01-01"), "date de fin antérieure"),
        (VALID.replace("## Tâches\n", "Texte orphelin.\n## Tâches\n"), "texte avant la première section"),
    ],
)
def test_parse_example_rejects_invalid_files(text, message):
    with pytest.raises(ExampleError, match=message):
        parse_example(text, "x")


def test_parse_inline_handles_plain_text():
    assert parse_inline("Texte simple") == (Span("Texte simple"),)


def test_count_words():
    blocks = (Block((Span("Je développe "), Span("le manche", bold=True))),)
    assert count_words(blocks) == 4


def _example_with(taches_words: int, moyens_words: int = 60, avec_qui_words: int = 40, extra: str = "") -> str:
    taches = "Je " + " ".join(["code"] * (taches_words - 1)) + extra
    moyens = " ".join(["outil"] * moyens_words)
    avec_qui = " ".join(["seul"] * avec_qui_words)
    return VALID.replace(
        "Je développe le **manche interactif**\nsur deux lignes.\n\n- Je crée `FretBoard.tsx`.\n- Je teste.",
        taches,
    ).replace("React 19.", moyens).replace("Seul.", avec_qui)


def test_lint_accepts_example_within_budget():
    assert lint_example(parse_example(_example_with(250), "ok")) == []


def test_lint_reports_word_budget_problems():
    problems = lint_example(parse_example(_example_with(100, moyens_words=200), "x"))

    assert "Tâches : 100 mots (minimum 180)" in problems
    assert "Moyens : 200 mots (maximum 160)" in problems


def test_lint_requires_first_person_and_forbids_nous():
    text = _example_with(250).replace("Je code", "Il code", 1)
    problems = lint_example(parse_example(text.replace("Rien.", "Nous testons."), "x"))

    assert "Tâches : rédiger à la première personne (« je »)" in problems
    assert "Éviter « nous » : le dossier est individuel" in problems


def test_lint_reports_total_budget():
    text = _example_with(380, moyens_words=160, avec_qui_words=100).replace("Rien.", " ".join(["mot"] * 20))
    problems = lint_example(parse_example(text, "x"))
    assert "Total : 660 mots (maximum 650)" in problems
```

- [ ] **Step 3: Lancer les tests (échec attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest tests/test_markdown.py -q`
Expected: FAIL avec `ModuleNotFoundError: No module named 'dp_markdown'`.

- [ ] **Step 4: Écrire `dp_markdown.py`**

```python
"""Lecture des exemples du dossier professionnel rédigés en Markdown, et règles de rédaction."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date


class ExampleError(ValueError):
    """Fichier d'exemple invalide."""


@dataclass(frozen=True)
class Span:
    text: str
    bold: bool = False
    code: bool = False


@dataclass(frozen=True)
class Block:
    spans: tuple[Span, ...]
    bullet: bool = False


@dataclass(frozen=True)
class Example:
    slug: str
    activite: int
    exemple: int
    service: str
    du: date
    au: date
    sections: Mapping[str, tuple[Block, ...]]


FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)
INLINE = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`")
REQUIRED_KEYS = ("activite", "exemple", "service", "du", "au")
HEADINGS = {
    "tâches": "taches",
    "moyens": "moyens",
    "avec qui": "avec_qui",
    "informations complémentaires": "complements",
}
REQUIRED_SECTIONS = ("taches", "moyens", "avec_qui")
SECTION_LABELS = {
    "taches": "Tâches",
    "moyens": "Moyens",
    "avec_qui": "Avec qui",
    "complements": "Informations complémentaires",
}
# (minimum, maximum) de mots par rubrique : environ 2 pages par exemple dans le modèle.
WORD_LIMITS = {
    "taches": (180, 380),
    "moyens": (40, 160),
    "avec_qui": (20, 100),
    "complements": (0, 120),
}
MAX_TOTAL_WORDS = 650
FIRST_PERSON = re.compile(r"\b(?:je|me|mon|ma|mes)\b|\b[jm]['’]", re.I)
NOUS = re.compile(r"\bnous\b", re.I)


def parse_inline(text: str) -> tuple[Span, ...]:
    spans: list[Span] = []
    position = 0
    for match in INLINE.finditer(text):
        if match.start() > position:
            spans.append(Span(text[position : match.start()]))
        if match.group(1) is not None:
            spans.append(Span(match.group(1), bold=True))
        else:
            spans.append(Span(match.group(2), code=True))
        position = match.end()
    if position < len(text):
        spans.append(Span(text[position:]))
    return tuple(spans)


def _parse_front_matter(raw: str, slug: str) -> dict[str, str]:
    meta: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise ExampleError(f"{slug} : ligne d'en-tête invalide « {line} »")
        meta[key.strip()] = value.strip()
    missing = [key for key in REQUIRED_KEYS if not meta.get(key)]
    if missing:
        raise ExampleError(f"{slug} : champs manquants {', '.join(missing)}")
    return meta


def _parse_sections(body: str, slug: str) -> dict[str, tuple[Block, ...]]:
    sections: dict[str, list[Block]] = {}
    current: str | None = None
    paragraph: list[str] = []

    def flush() -> None:
        if paragraph and current is not None:
            sections[current].append(Block(parse_inline(" ".join(paragraph))))
        paragraph.clear()

    for raw in body.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            flush()
            title = line[3:].strip()
            key = HEADINGS.get(title.casefold())
            if key is None:
                raise ExampleError(f"{slug} : section inconnue « {title} »")
            if key in sections:
                raise ExampleError(f"{slug} : section « {title} » en double")
            current = key
            sections[current] = []
        elif not line:
            flush()
        elif current is None:
            raise ExampleError(f"{slug} : texte avant la première section")
        elif line.startswith("- "):
            flush()
            sections[current].append(Block(parse_inline(line[2:].strip()), bullet=True))
        else:
            paragraph.append(line)
    flush()

    missing = [key for key in REQUIRED_SECTIONS if not sections.get(key)]
    if missing:
        raise ExampleError(f"{slug} : sections manquantes {', '.join(missing)}")
    return {key: tuple(blocks) for key, blocks in sections.items()}


def parse_example(text: str, slug: str) -> Example:
    match = FRONT_MATTER.match(text.replace("\r\n", "\n"))
    if match is None:
        raise ExampleError(f"{slug} : en-tête --- manquant")
    meta = _parse_front_matter(match.group(1), slug)
    try:
        activite, exemple = int(meta["activite"]), int(meta["exemple"])
        du, au = date.fromisoformat(meta["du"]), date.fromisoformat(meta["au"])
    except ValueError as exc:
        raise ExampleError(f"{slug} : en-tête invalide ({exc})") from exc
    if au < du:
        raise ExampleError(f"{slug} : date de fin antérieure à la date de début")
    return Example(
        slug=slug,
        activite=activite,
        exemple=exemple,
        service=meta["service"],
        du=du,
        au=au,
        sections=_parse_sections(match.group(2), slug),
    )


def _text(blocks: Iterable[Block]) -> str:
    return " ".join(span.text for block in blocks for span in block.spans)


def count_words(blocks: Iterable[Block]) -> int:
    return len(_text(blocks).split())


def lint_example(example: Example) -> list[str]:
    problems: list[str] = []
    total = 0
    for key, (minimum, maximum) in WORD_LIMITS.items():
        words = count_words(example.sections.get(key, ()))
        total += words
        label = SECTION_LABELS[key]
        if words < minimum:
            problems.append(f"{label} : {words} mots (minimum {minimum})")
        if words > maximum:
            problems.append(f"{label} : {words} mots (maximum {maximum})")
    if total > MAX_TOTAL_WORDS:
        problems.append(f"Total : {total} mots (maximum {MAX_TOTAL_WORDS})")
    if not FIRST_PERSON.search(_text(example.sections["taches"])):
        problems.append("Tâches : rédiger à la première personne (« je »)")
    if NOUS.search(_text(block for blocks in example.sections.values() for block in blocks)):
        problems.append("Éviter « nous » : le dossier est individuel")
    return problems
```

- [ ] **Step 5: Lancer les tests (succès attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest tests/test_markdown.py -q`
Expected: PASS (tous les tests).

- [ ] **Step 6: Écrire `lint_examples.py`**

```python
"""Contrôle les exemples du dossier professionnel (structure, budget de mots, « je »)."""

from __future__ import annotations

import sys
from pathlib import Path

from dp_markdown import ExampleError, lint_example, parse_example

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "exemples"


def main(argv: list[str] | None = None) -> int:
    paths = [Path(arg) for arg in (argv if argv is not None else sys.argv[1:])]
    if not paths:
        paths = sorted(EXAMPLES_DIR.glob("*.md"))
    failed = False
    for path in paths:
        try:
            problems = lint_example(parse_example(path.read_text(encoding="utf-8"), path.stem))
        except ExampleError as exc:
            problems = [str(exc)]
        status = "OK" if not problems else "À REVOIR"
        print(f"{path.name} : {status}")
        for problem in problems:
            print(f"  - {problem}")
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
```

Run: `cd docs/dossier-pro/outils && .venv/bin/python lint_examples.py`
Expected: aucune sortie (le dossier `exemples/` n'existe pas encore), code 0.

- [ ] **Step 7: Commit**

```bash
git add docs/dossier-pro/outils/requirements.txt docs/dossier-pro/outils/pytest.ini docs/dossier-pro/outils/dp_markdown.py docs/dossier-pro/outils/lint_examples.py docs/dossier-pro/outils/tests/test_markdown.py
git commit -m "feat(dp): parse and lint Markdown professional dossier examples"
git push
```

---

### Task 2: Remplissage du modèle officiel (`.docx`)

**Files:**
- Create: `docs/dossier-pro/modele/dossier-professionnel-cda.docx` (copie de `/Users/tanghynguyen/Downloads/Dossier professionnel CDA.docx`)
- Create: `docs/dossier-pro/dp.json`
- Create: `docs/dossier-pro/candidat.example.json`
- Modify: `.gitignore` (racine du dépôt)
- Create: `docs/dossier-pro/outils/dp_docx.py`
- Create: `docs/dossier-pro/outils/build_dp.py`
- Test: `docs/dossier-pro/outils/tests/conftest.py`, `docs/dossier-pro/outils/tests/test_build.py`

**Interfaces:**
- Consumes (Task 1): `Block`, `Span`, `Example`, `ExampleError`, `parse_example`.
- Produces:
  - `dp_docx.TemplateError(RuntimeError)`
  - `dp_docx.EXPECTED_EXAMPLES: frozenset[tuple[int, int]]`
  - `dp_docx.ExampleSlots` (champs `taches`, `moyens`, `avec_qui`, `complements`, `organisme`, `service`, `dates: list`)
  - `dp_docx.find_example_slots(document) -> dict[tuple[int, int], ExampleSlots]`
  - `dp_docx.find_sdt_by_text(document, label: str)`
  - `dp_docx.find_illustration_slots(document) -> list[tuple[sdt, sdt]]`
  - `dp_docx.fill_text(sdt, value: str)`, `fill_date(sdt, value: date)`, `fill_rich(sdt, blocks: tuple[Block, ...])`, `fill_picture(document, sdt, image: Path)`, `fit_image(px_width, px_height) -> tuple[int, int]`
  - `dp_docx.text_of(element) -> str`, `dp_docx.official_text(document) -> str`, `dp_docx.PLACEHOLDER_STYLE`
  - `build_dp.ROOT`, `build_dp.TEMPLATE`, `build_dp.OUTPUT`
  - `build_dp.load_examples(directory: Path) -> dict[tuple[int, int], Example]`
  - `build_dp.build(template: Path, examples, config: dict, candidat: dict, output: Path, base_dir: Path, strict: bool = False) -> list[str]` (renvoie les avertissements)
  - `build_dp.build_from_repo(output: Path = OUTPUT, strict: bool = False) -> list[str]`

- [ ] **Step 1: Copier le modèle et créer la configuration**

```bash
mkdir -p docs/dossier-pro/modele
cp "/Users/tanghynguyen/Downloads/Dossier professionnel CDA.docx" docs/dossier-pro/modele/dossier-professionnel-cda.docx
```

`docs/dossier-pro/dp.json` :

```json
{
  "titre": "Concepteur Développeur d'Applications",
  "organisme": "C2RT",
  "illustrations": [
    {
      "titre": "Guitar App — page Accords : manche CAGED, diagramme d'accord et lecteur de progressions",
      "image": "../../semaine-02-guitar-app/docs/screenshots/accords.png"
    },
    {
      "titre": "Architecture de Guitar App : front Next.js (Vercel), API FastAPI (Render) et services externes",
      "image": "conception/architecture.png"
    },
    {
      "titre": "Modèle conceptuel des données (Merise)",
      "image": "conception/mcd.png"
    }
  ]
}
```

`docs/dossier-pro/candidat.example.json` :

```json
{
  "nom_naissance": "",
  "nom_usage": "",
  "prenom": "",
  "adresse": "",
  "code_postal_ville": "",
  "ville_signature": "",
  "date_signature": ""
}
```

Ajouter à la fin du `.gitignore` racine :

```gitignore

# Dossier professionnel : informations personnelles
docs/dossier-pro/candidat.local.json
```

- [ ] **Step 2: Écrire les tests**

`docs/dossier-pro/outils/tests/conftest.py` :

```python
import json
from pathlib import Path

import pytest

from build_dp import ROOT

EXAMPLE = """---
activite: {activite}
exemple: {exemple}
service: Formation CDA — projet Guitar App
du: 2026-05-15
au: 2026-11-19
---
## Tâches
Je configure **Prisma** avec `pnpm` pour l'exemple {activite}-{exemple}.

- Je crée le dépôt.
- Je rédige le README.

## Moyens
Next.js et FastAPI.

## Avec qui
Seul, suivi par les formateurs du C2RT.
"""

ALL_KEYS = [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3)]


def write_examples(directory: Path, keys=ALL_KEYS) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    for activite, exemple in keys:
        (directory / f"at{activite}-{exemple}.md").write_text(
            EXAMPLE.format(activite=activite, exemple=exemple), encoding="utf-8"
        )
    return directory


@pytest.fixture
def config() -> dict:
    return json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
```

`docs/dossier-pro/outils/tests/test_build.py` :

```python
from datetime import date

import pytest
from docx import Document
from docx.oxml.ns import qn

from build_dp import ROOT, TEMPLATE, build, load_examples
from conftest import ALL_KEYS, write_examples
from dp_docx import (
    EXPECTED_EXAMPLES,
    PLACEHOLDER_STYLE,
    TemplateError,
    fill_date,
    fill_rich,
    fill_text,
    find_example_slots,
    find_illustration_slots,
    find_sdt_by_text,
    fit_image,
    official_text,
    text_of,
)
from dp_markdown import Block, ExampleError, Span


def template():
    return Document(str(TEMPLATE))


def test_find_example_slots_covers_the_eleven_examples():
    slots = find_example_slots(template())

    assert set(slots) == EXPECTED_EXAMPLES
    for slot in slots.values():
        assert None not in (slot.taches, slot.moyens, slot.avec_qui, slot.complements, slot.organisme, slot.service)
        assert len(slot.dates) == 2


def test_fill_text_replaces_placeholder():
    sdt = find_example_slots(template())[(1, 1)].organisme

    fill_text(sdt, "C2RT")

    assert text_of(sdt).strip() == "C2RT"
    assert sdt.find(qn("w:sdtPr")).find(qn("w:showingPlcHdr")) is None
    styles = [s.get(qn("w:val")) for s in sdt.iter(qn("w:rStyle"))]
    assert PLACEHOLDER_STYLE not in styles
    assert not list(sdt.find(qn("w:sdtContent")).iter(qn("w:shd")))


def test_fill_date_sets_full_date_and_display_text():
    sdt = find_example_slots(template())[(2, 3)].dates[0]

    fill_date(sdt, date(2026, 6, 16))

    assert sdt.find(qn("w:sdtPr")).find(qn("w:date")).get(qn("w:fullDate")) == "2026-06-16T00:00:00Z"
    assert text_of(sdt).strip() == "16/06/2026"


def test_fill_rich_writes_paragraphs_with_bold_code_and_bullets():
    sdt = find_example_slots(template())[(1, 2)].taches
    blocks = (
        Block((Span("Je développe le "), Span("manche", bold=True), Span(" dans "), Span("FretBoard.tsx", code=True))),
        Block((Span("Je teste."),), bullet=True),
    )

    fill_rich(sdt, blocks)

    paragraphs = sdt.find(qn("w:sdtContent")).findall(qn("w:p"))
    assert [text_of(p) for p in paragraphs] == ["Je développe le manche dans FretBoard.tsx", "– Je teste."]
    runs = paragraphs[0].findall(qn("w:r"))
    bold = runs[1].find(qn("w:rPr")).find(qn("w:b"))
    assert bold is not None and bold.get(qn("w:val")) is None
    fonts = runs[3].find(qn("w:rPr")).find(qn("w:rFonts"))
    assert fonts.get(qn("w:ascii")) == "Consolas"
    assert "Cliquez" not in text_of(sdt)


def test_fill_rich_with_no_blocks_leaves_an_empty_paragraph():
    sdt = find_example_slots(template())[(1, 1)].complements

    fill_rich(sdt, ())

    assert text_of(sdt) == ""
    assert len(sdt.find(qn("w:sdtContent")).findall(qn("w:p"))) == 1


def test_find_sdt_by_text_requires_a_unique_match():
    assert text_of(find_sdt_by_text(template(), "Intitulé du titre professionnel")).strip()
    with pytest.raises(TemplateError, match="trouvé 0 fois"):
        find_sdt_by_text(template(), "Champ inexistant")


def test_find_illustration_slots_returns_three_pairs():
    assert len(find_illustration_slots(template())) == 3


def test_fit_image_keeps_ratio_inside_the_box():
    width, height = fit_image(2000, 1000)
    assert width == 5_760_000 and height == 2_880_000
    width, height = fit_image(1000, 2000)
    assert height == 3_600_000 and width == 1_800_000


def test_build_fills_examples_and_keeps_official_text(tmp_path, config):
    output = tmp_path / "dp.docx"
    examples = load_examples(write_examples(tmp_path / "exemples"))

    warnings = build(TEMPLATE, examples, config, {}, output, ROOT, strict=True)

    document = Document(str(output))
    assert official_text(document) == official_text(template())
    body = text_of(document.element.body)
    assert "Cliquez ou appuyez ici" not in body
    assert "Cliquez ici pour entrer un titre" not in body
    assert "Choisir une date." not in body
    assert "Je configure Prisma avec pnpm pour l'exemple 3-3." in body
    assert "Concepteur Développeur d'Applications" in body
    assert warnings == ["informations personnelles à compléter (candidat.local.json)"]


def test_build_embeds_the_three_illustrations(tmp_path, config):
    output = tmp_path / "dp.docx"
    build(TEMPLATE, load_examples(write_examples(tmp_path / "exemples")), config, {}, output, ROOT)

    document = Document(str(output))
    embeds = [blip.get(qn("r:embed")) for title, picture in find_illustration_slots(document) for blip in picture.iter(qn("a:blip"))]
    assert len(set(embeds)) == 3
    assert "rId8" not in embeds


def test_build_fills_candidate_information(tmp_path, config):
    output = tmp_path / "dp.docx"
    candidat = {
        "nom_naissance": "Dupont",
        "nom_usage": "",
        "prenom": "Jean",
        "adresse": "1 rue de la Paix",
        "code_postal_ville": "75000 PARIS",
        "ville_signature": "Paris",
        "date_signature": "2026-12-18",
    }

    warnings = build(TEMPLATE, load_examples(write_examples(tmp_path / "exemples")), config, candidat, output, ROOT)

    body = text_of(Document(str(output)).element.body)
    assert "Je soussigné(e) DUPONT Jean" in body
    assert "Fait à Paris, le 18/12/2026" in body
    assert warnings == []


def test_build_warns_about_missing_examples_and_strict_mode_fails(tmp_path, config):
    examples = load_examples(write_examples(tmp_path / "exemples", ALL_KEYS[:-1]))

    warnings = build(TEMPLATE, examples, config, {}, tmp_path / "dp.docx", ROOT)
    assert "exemple 3-3 non rédigé" in warnings

    with pytest.raises(ExampleError, match="exemple 3-3 non rédigé"):
        build(TEMPLATE, examples, config, {}, tmp_path / "dp.docx", ROOT, strict=True)


def test_load_examples_rejects_duplicates_and_build_rejects_unknown(tmp_path, config):
    directory = write_examples(tmp_path / "exemples", [(1, 1)])
    (directory / "copie.md").write_text((directory / "at1-1.md").read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(ExampleError, match="déjà défini"):
        load_examples(directory)

    other = write_examples(tmp_path / "autres", [(4, 1)])
    with pytest.raises(ExampleError, match="hors modèle"):
        build(TEMPLATE, load_examples(other), config, {}, tmp_path / "dp.docx", ROOT)
```

- [ ] **Step 3: Lancer les tests (échec attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest tests/test_build.py -q`
Expected: FAIL avec `ModuleNotFoundError: No module named 'build_dp'`.

- [ ] **Step 4: Écrire `dp_docx.py`**

```python
"""Repérage et remplissage des contrôles de contenu du modèle officiel de dossier professionnel."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

from dp_markdown import Block, Span

PLACEHOLDER_STYLE = "Textedelespacerserv"
MAX_IMAGE_WIDTH_EMU = 5_760_000  # 16 cm
MAX_IMAGE_HEIGHT_EMU = 3_600_000  # 10 cm
EXPECTED_EXAMPLES = frozenset(
    {(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3)}
)
RUBRIQUES = (
    ("1. Décrivez", "taches"),
    ("2. Précisez", "moyens"),
    ("3. Avec qui", "avec_qui"),
    ("5. Informations", "complements"),
)
ILLUSTRATIONS_HEADING = "Document(s) illustrant(s) la pratique professionnelle"
ANNEXES_HEADING = "Annexe(s)"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
CODE_FONT = "Consolas"


class TemplateError(RuntimeError):
    """Le modèle ne correspond pas à la structure attendue."""


@dataclass
class ExampleSlots:
    taches: etree._Element | None = None
    moyens: etree._Element | None = None
    avec_qui: etree._Element | None = None
    complements: etree._Element | None = None
    organisme: etree._Element | None = None
    service: etree._Element | None = None
    dates: list[etree._Element] = field(default_factory=list)


def _local(element: etree._Element) -> str:
    return etree.QName(element).localname


def text_of(element: etree._Element) -> str:
    return "".join(t.text or "" for t in element.iter(qn("w:t")))


def official_text(document) -> str:
    """Texte du document hors contrôles de contenu : il ne doit jamais changer."""
    parts = []
    for t in document.element.body.iter(qn("w:t")):
        if not any(_local(ancestor) == "sdt" for ancestor in t.iterancestors()):
            parts.append(t.text or "")
    return "".join(parts)


def _sdt_kind(sdt: etree._Element) -> str:
    properties = sdt.find(qn("w:sdtPr"))
    for kind in ("text", "date", "picture"):
        if properties is not None and properties.find(qn(f"w:{kind}")) is not None:
            return kind
    return "rich"


def _last_text_sdt(row: etree._Element) -> etree._Element | None:
    candidates = [sdt for sdt in row.iter(qn("w:sdt")) if _sdt_kind(sdt) == "text"]
    return candidates[-1] if candidates else None


def find_example_slots(document) -> dict[tuple[int, int], ExampleSlots]:
    slots: dict[tuple[int, int], ExampleSlots] = {}
    activite: int | None = None
    current: ExampleSlots | None = None
    pending: str | None = None
    for element in document.element.body.iterchildren():
        tag = _local(element)
        if tag == "p":
            text = text_of(element).strip()
            pending = None
            if text.startswith("Activité - Type"):
                activite = int(text.rsplit(" ", 1)[-1])
            elif text.startswith("Exemple n°") and activite is not None:
                current = ExampleSlots()
                slots[(activite, int(text.rsplit(" ", 1)[-1]))] = current
            elif current is not None:
                pending = next((key for prefix, key in RUBRIQUES if text.startswith(prefix)), None)
        elif tag == "sdt" and current is not None and pending is not None:
            setattr(current, pending, element)
            pending = None
        elif tag == "tbl" and current is not None and current.organisme is None:
            rows = element.findall(qn("w:tr"))
            if len(rows) != 3:
                raise TemplateError("tableau de contexte inattendu")
            current.organisme = _last_text_sdt(rows[0])
            current.service = _last_text_sdt(rows[1])
            current.dates = [sdt for sdt in rows[2].iter(qn("w:sdt")) if _sdt_kind(sdt) == "date"]
            pending = None
        else:
            pending = None

    if set(slots) != EXPECTED_EXAMPLES:
        raise TemplateError(f"exemples trouvés dans le modèle : {sorted(slots)}")
    for key, slot in slots.items():
        fields = (slot.taches, slot.moyens, slot.avec_qui, slot.complements, slot.organisme, slot.service)
        if None in fields or len(slot.dates) != 2:
            raise TemplateError(f"champs incomplets pour l'exemple {key[0]}-{key[1]}")
    return slots


def find_sdt_by_text(document, label: str) -> etree._Element:
    matches = [
        sdt
        for sdt in document.element.body.iter(qn("w:sdt"))
        if text_of(sdt.find(qn("w:sdtContent"))).strip() == label
    ]
    if len(matches) != 1:
        raise TemplateError(f"champ « {label} » trouvé {len(matches)} fois")
    return matches[0]


def find_illustration_slots(document) -> list[tuple[etree._Element, etree._Element]]:
    inside = False
    found: list[etree._Element] = []
    for element in document.element.body.iterchildren():
        if _local(element) == "p":
            # Égalité stricte : les entrées du sommaire portent le même texte suivi du numéro de page.
            text = text_of(element).strip()
            if text == ILLUSTRATIONS_HEADING:
                inside = True
            elif inside and text == ANNEXES_HEADING:
                break
        elif inside and _local(element) == "sdt":
            found.append(element)
    pairs = list(zip(found[0::2], found[1::2]))
    if not pairs or any(_sdt_kind(t) != "text" or _sdt_kind(p) != "picture" for t, p in pairs):
        raise TemplateError("emplacements d'illustration introuvables")
    return pairs


def _clear_placeholder(sdt: etree._Element) -> None:
    properties = sdt.find(qn("w:sdtPr"))
    flag = properties.find(qn("w:showingPlcHdr"))
    if flag is not None:
        properties.remove(flag)
    content = sdt.find(qn("w:sdtContent"))
    for style in list(content.iter(qn("w:rStyle"))):
        if style.get(qn("w:val")) == PLACEHOLDER_STYLE:
            style.getparent().remove(style)
    for shading in list(content.iter(qn("w:shd"))):
        if _local(shading.getparent()) == "rPr":
            shading.getparent().remove(shading)


def _set_texts(sdt: etree._Element, value: str) -> None:
    texts = list(sdt.find(qn("w:sdtContent")).iter(qn("w:t")))
    if not texts:
        raise TemplateError("contrôle de contenu sans zone de texte")
    texts[0].text = value
    texts[0].set(XML_SPACE, "preserve")
    for extra in texts[1:]:
        extra.text = ""


def fill_text(sdt: etree._Element, value: str) -> None:
    _clear_placeholder(sdt)
    _set_texts(sdt, value)


def fill_date(sdt: etree._Element, value: date) -> None:
    _clear_placeholder(sdt)
    sdt.find(qn("w:sdtPr")).find(qn("w:date")).set(qn("w:fullDate"), f"{value.isoformat()}T00:00:00Z")
    _set_texts(sdt, value.strftime("%d/%m/%Y"))


def _run(span: Span, base_rpr: etree._Element | None) -> etree._Element:
    run = OxmlElement("w:r")
    rpr = deepcopy(base_rpr) if base_rpr is not None else OxmlElement("w:rPr")
    leading = sum(1 for child in rpr if _local(child) in ("rStyle", "rFonts"))
    if span.bold:
        bold = rpr.find(qn("w:b"))
        if bold is None:
            bold = OxmlElement("w:b")
            rpr.insert(leading, bold)
        bold.attrib.pop(qn("w:val"), None)
    if span.code:
        fonts = OxmlElement("w:rFonts")
        for attribute in ("w:ascii", "w:hAnsi", "w:cs"):
            fonts.set(qn(attribute), CODE_FONT)
        has_style = len(rpr) > 0 and _local(rpr[0]) == "rStyle"
        rpr.insert(1 if has_style else 0, fonts)
    run.append(rpr)
    text = OxmlElement("w:t")
    text.text = span.text
    text.set(XML_SPACE, "preserve")
    run.append(text)
    return run


def fill_rich(sdt: etree._Element, blocks: tuple[Block, ...]) -> None:
    properties = sdt.find(qn("w:sdtPr"))
    content = sdt.find(qn("w:sdtContent"))
    model = content.find(qn("w:p"))
    if model is None:
        raise TemplateError("rubrique sans paragraphe modèle")
    base_rpr = properties.find(qn("w:rPr"))
    _clear_placeholder(sdt)
    for child in list(content):
        content.remove(child)
    for index, block in enumerate(blocks or (Block(()),)):
        paragraph = deepcopy(model)
        for attribute in list(paragraph.attrib):
            if attribute.startswith(f"{{{W14}}}"):
                del paragraph.attrib[attribute]
        for child in list(paragraph):
            if _local(child) != "pPr":
                paragraph.remove(child)
        if index > 0:
            spacing = paragraph.find(qn("w:pPr")).find(qn("w:spacing"))
            if spacing is not None:
                spacing.set(qn("w:before"), "60")
        spans = ((Span("– "),) + block.spans) if block.bullet else block.spans
        for span in spans:
            paragraph.append(_run(span, base_rpr))
        content.append(paragraph)


def fit_image(px_width: int, px_height: int) -> tuple[int, int]:
    scale = min(MAX_IMAGE_WIDTH_EMU / px_width, MAX_IMAGE_HEIGHT_EMU / px_height)
    return int(px_width * scale), int(px_height * scale)


def fill_picture(document, sdt: etree._Element, image: Path) -> None:
    if not image.is_file():
        raise TemplateError(f"image introuvable : {image}")
    relationship_id, picture = document.part.get_or_add_image(str(image))
    width, height = fit_image(picture.px_width, picture.px_height)
    _clear_placeholder(sdt)
    for blip in sdt.iter(qn("a:blip")):
        blip.set(qn("r:embed"), relationship_id)
    for extent in sdt.iter(qn("wp:extent")):
        extent.set("cx", str(width))
        extent.set("cy", str(height))
    for ext in sdt.iter(qn("a:ext")):
        if ext.get("cx") is not None:
            ext.set("cx", str(width))
            ext.set("cy", str(height))
```

- [ ] **Step 5: Écrire `build_dp.py`**

```python
"""Génère le dossier professionnel (.docx) à partir du modèle officiel et des exemples Markdown."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from docx import Document

from dp_docx import (
    TemplateError,
    fill_date,
    fill_picture,
    fill_rich,
    fill_text,
    find_example_slots,
    find_illustration_slots,
    find_sdt_by_text,
)
from dp_markdown import Example, ExampleError, parse_example

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "modele" / "dossier-professionnel-cda.docx"
OUTPUT = ROOT / "dist" / "dossier-professionnel-cda.docx"
CANDIDAT_FIELDS = {
    "nom_naissance": "Nom de naissance",
    "nom_usage": "Nom d'usage",
    "prenom": "Prénom",
    "adresse": "Adresse",
    "code_postal_ville": "Code Postal VILLE",
    "ville_signature": "Ville",
}
CANDIDAT_WARNING = "informations personnelles à compléter (candidat.local.json)"


def load_examples(directory: Path) -> dict[tuple[int, int], Example]:
    examples: dict[tuple[int, int], Example] = {}
    for path in sorted(directory.glob("*.md")):
        example = parse_example(path.read_text(encoding="utf-8"), path.stem)
        key = (example.activite, example.exemple)
        if key in examples:
            raise ExampleError(f"{path.stem} : exemple {key[0]}-{key[1]} déjà défini par {examples[key].slug}")
        examples[key] = example
    return examples


def _fill_example(slots, example: Example, organisme: str) -> None:
    fill_rich(slots.taches, example.sections["taches"])
    fill_rich(slots.moyens, example.sections["moyens"])
    fill_rich(slots.avec_qui, example.sections["avec_qui"])
    fill_rich(slots.complements, example.sections.get("complements", ()))
    fill_text(slots.organisme, organisme)
    fill_text(slots.service, example.service)
    fill_date(slots.dates[0], example.du)
    fill_date(slots.dates[1], example.au)


def _fill_candidat(document, candidat: dict) -> bool:
    """Remplit les informations personnelles fournies ; renvoie False s'il en manque."""
    complete = True
    for key, label in CANDIDAT_FIELDS.items():
        value = (candidat.get(key) or "").strip()
        if value:
            fill_text(find_sdt_by_text(document, label), value)
        elif key != "nom_usage":
            complete = False
    nom = (candidat.get("nom_usage") or candidat.get("nom_naissance") or "").strip()
    prenom = (candidat.get("prenom") or "").strip()
    if nom and prenom:
        fill_text(find_sdt_by_text(document, "NOM Prénom"), f"{nom.upper()} {prenom}")
    signature = (candidat.get("date_signature") or "").strip()
    if signature:
        fill_date(find_sdt_by_text(document, "date"), date.fromisoformat(signature))
    else:
        complete = False
    return complete


def build(
    template: Path,
    examples: dict[tuple[int, int], Example],
    config: dict,
    candidat: dict,
    output: Path,
    base_dir: Path,
    strict: bool = False,
) -> list[str]:
    document = Document(str(template))
    slots = find_example_slots(document)
    unknown = sorted(set(examples) - set(slots))
    if unknown:
        raise ExampleError(f"exemples hors modèle : {unknown}")

    warnings: list[str] = []
    for key in sorted(slots):
        example = examples.get(key)
        if example is None:
            message = f"exemple {key[0]}-{key[1]} non rédigé"
            if strict:
                raise ExampleError(message)
            warnings.append(message)
            continue
        _fill_example(slots[key], example, config["organisme"])

    fill_text(find_sdt_by_text(document, "Intitulé du titre professionnel"), config["titre"])
    if not _fill_candidat(document, candidat):
        warnings.append(CANDIDAT_WARNING)

    pairs = find_illustration_slots(document)
    illustrations = config.get("illustrations", [])
    if len(illustrations) > len(pairs):
        raise TemplateError(f"{len(illustrations)} illustrations pour {len(pairs)} emplacements")
    for (title_sdt, picture_sdt), item in zip(pairs, illustrations):
        fill_text(title_sdt, item["titre"])
        fill_picture(document, picture_sdt, (base_dir / item["image"]).resolve())

    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output))
    return warnings


def build_from_repo(output: Path = OUTPUT, strict: bool = False) -> list[str]:
    config = json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
    candidat_path = ROOT / "candidat.local.json"
    candidat = json.loads(candidat_path.read_text(encoding="utf-8")) if candidat_path.exists() else {}
    return build(TEMPLATE, load_examples(ROOT / "exemples"), config, candidat, output, ROOT, strict=strict)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exige les 11 exemples")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    try:
        warnings = build_from_repo(args.output, strict=args.strict)
    except (ExampleError, TemplateError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"Attention : {warning}")
    print(f"Dossier généré : {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 6: Lancer les tests (succès attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest -q`
Expected: PASS (tests de Task 1 et Task 2).

- [ ] **Step 7: Vérifier l'ouverture dans LibreOffice**

```bash
cd docs/dossier-pro/outils && rm -rf /tmp/dp-check && .venv/bin/python -c "
import json, sys
from pathlib import Path
sys.path.insert(0, 'tests')
from build_dp import ROOT, TEMPLATE, build, load_examples
from conftest import write_examples
out = Path('/tmp/dp-check')
config = json.loads((ROOT / 'dp.json').read_text(encoding='utf-8'))
print(build(TEMPLATE, load_examples(write_examples(out / 'ex')), config, {}, out / 'dp.docx', ROOT))
"
/Applications/LibreOffice.app/Contents/MacOS/soffice --headless -env:UserInstallation=file:///tmp/lo-dossier-pro --convert-to pdf --outdir /tmp/dp-check /tmp/dp-check/dp.docx
.venv/bin/python -c "
import pypdfium2 as pdfium
document = pdfium.PdfDocument('/tmp/dp-check/dp.pdf')
for index in (0, 3, len(document) - 2):
    document[index].render(scale=1).to_pil().save(f'/tmp/dp-check/page-{index + 1:02d}.png')
"
```

Expected: affiche `['informations personnelles à compléter (candidat.local.json)']`, conversion sans erreur. Lire les images `/tmp/dp-check/page-01.png` (titre visé renseigné), `page-04.png` (exemple 1-1 : texte dans l'encadré, sans surlignage bleu ni texte d'aide gris, organisme, service et dates renseignés) et l'avant-dernière page (3 illustrations avec leur titre).

- [ ] **Step 8: Commit**

```bash
git add .gitignore docs/dossier-pro/modele/dossier-professionnel-cda.docx docs/dossier-pro/dp.json docs/dossier-pro/candidat.example.json docs/dossier-pro/outils/dp_docx.py docs/dossier-pro/outils/build_dp.py docs/dossier-pro/outils/tests/conftest.py docs/dossier-pro/outils/tests/test_build.py
git commit -m "feat(dp): fill official dossier template content controls from Markdown examples"
git push
```

---

### Task 3: Conversion LibreOffice, sommaire et contrôles de pagination

**Files:**
- Create: `docs/dossier-pro/outils/dp_pdf.py`
- Create: `docs/dossier-pro/outils/finalize_dp.py`
- Test: `docs/dossier-pro/outils/tests/test_pdf.py`

**Interfaces:**
- Consumes (Task 2): `build_dp.build_from_repo`, `build_dp.build`, `build_dp.OUTPUT`, `build_dp.TEMPLATE`, `build_dp.ROOT`, `build_dp.load_examples`.
- Produces:
  - `dp_pdf.Heading(level: int, title: str, page: int)` (dataclass figée)
  - `dp_pdf.ExampleSpan(title: str, first_page: int, pages: int)` (dataclass figée)
  - `dp_pdf.find_soffice() -> str`, `dp_pdf.convert(source: Path, fmt: str, outdir: Path) -> Path`
  - `dp_pdf.normalize(title: str) -> str`
  - `dp_pdf.read_outline(pdf: Path) -> list[Heading]`, `dp_pdf.page_count(pdf: Path) -> int`
  - `dp_pdf.read_toc(document) -> list[TocEntry]`, `dp_pdf.toc_pages(document) -> list[str]`, `dp_pdf.update_toc(document, headings) -> int`
  - `dp_pdf.example_spans(headings) -> list[ExampleSpan]`
  - `dp_pdf.check_pagination(headings, total_pages) -> tuple[list[str], list[str]]` (erreurs, avertissements)
  - `dp_pdf.render_pages(pdf: Path, outdir: Path, scale: float = 1.0) -> list[Path]`
  - `finalize_dp.finalize(strict: bool = False, pages: bool = False) -> int` (code de sortie)

- [ ] **Step 1: Écrire les tests**

`docs/dossier-pro/outils/tests/test_pdf.py` :

```python
import json
import shutil

import pytest
from docx import Document

from build_dp import ROOT, TEMPLATE, build, load_examples
from conftest import write_examples
from dp_pdf import (
    ExampleSpan,
    Heading,
    check_pagination,
    convert,
    example_spans,
    find_soffice,
    normalize,
    page_count,
    read_outline,
    read_toc,
    toc_pages,
    update_toc,
)


def headings_for(example_pages: list[int], end_page: int) -> list[Heading]:
    headings = [Heading(0, "Sommaire", 3), Heading(0, "Exemples de pratique professionnelle", 4)]
    for index, page in enumerate(example_pages):
        headings.append(Heading(1, f"Activité {index}", page))
        headings.append(Heading(2, f"Compétence {index}", page))
    headings.append(Heading(0, "Titres, diplômes, CQP, attestations de formation", end_page))
    return headings


def test_normalize_ignores_case_accents_apostrophes_and_spaces():
    assert normalize("DÉVELOPPER  une   application") == normalize("Developper une application")
    assert normalize("Contribuer à la gestion d’un projet") == normalize("contribuer a la gestion d'un projet")


def test_example_spans_measure_each_example_until_the_next_section():
    spans = example_spans(headings_for([4, 6, 7], 10))

    assert spans == [
        ExampleSpan("Compétence 0", 4, 2),
        ExampleSpan("Compétence 1", 6, 1),
        ExampleSpan("Compétence 2", 7, 3),
    ]


def test_check_pagination_reports_errors_and_warnings():
    pages = [4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24]
    errors, warnings = check_pagination(headings_for(pages, 28), total_pages=31)

    assert "31 pages (maximum 30)" in errors
    assert "Compétence 10 : 4 pages (maximum 3)" in errors
    assert warnings == []

    pages = [4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25]
    errors, warnings = check_pagination(headings_for(pages, 27), total_pages=30)
    assert errors == []
    assert warnings == ["Compétence 0 : 3 pages (objectif 2)"]


def test_check_pagination_requires_eleven_examples():
    errors, _ = check_pagination(headings_for([4, 5], 6), total_pages=10)
    assert "2 exemples trouvés dans le PDF (11 attendus)" in errors


def test_read_toc_from_template():
    entries = read_toc(Document(str(TEMPLATE)))

    assert len(entries) == 30
    assert entries[0].title == "Titre professionnel visé"
    assert entries[-1].title == "Annexe(s)"
    assert toc_pages(Document(str(TEMPLATE)))[:4] == ["1", "2", "3", "4"]


def test_update_toc_writes_pdf_pages():
    document = Document(str(TEMPLATE))
    headings = [Heading(0, entry.title, 40 + index) for index, entry in enumerate(read_toc(document))]

    changed = update_toc(document, headings)

    assert changed == 30
    assert toc_pages(document) == [str(40 + index) for index in range(30)]


def test_update_toc_rejects_misaligned_titles():
    document = Document(str(TEMPLATE))
    headings = [Heading(0, f"Autre {index}", index) for index in range(30)]
    with pytest.raises(RuntimeError, match="sommaire désaligné"):
        update_toc(document, headings)


def _has_soffice() -> bool:
    try:
        find_soffice()
    except RuntimeError:
        return False
    return True


@pytest.mark.soffice
@pytest.mark.skipif(not _has_soffice(), reason="LibreOffice absent")
def test_converted_pdf_outline_matches_the_table_of_contents(tmp_path):
    config = json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
    docx_path = tmp_path / "dp.docx"
    build(TEMPLATE, load_examples(write_examples(tmp_path / "exemples")), config, {}, docx_path, ROOT)

    pdf = convert(docx_path, "pdf", tmp_path)
    headings = read_outline(pdf)

    assert len(headings) == 30
    assert sum(1 for h in headings if h.level == 2) == 11
    assert page_count(pdf) >= 18
    document = Document(str(docx_path))
    update_toc(document, headings)
    assert toc_pages(document) == [str(h.page) for h in headings]
```

- [ ] **Step 2: Lancer les tests (échec attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest tests/test_pdf.py -q`
Expected: FAIL avec `ModuleNotFoundError: No module named 'dp_pdf'`.

- [ ] **Step 3: Écrire `dp_pdf.py`**

```python
"""Conversion LibreOffice, mise à jour du sommaire et contrôles de pagination du dossier."""

from __future__ import annotations

import shutil
import subprocess
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from docx.oxml.ns import qn
from lxml import etree
from pypdf import PdfReader

SOFFICE_CANDIDATES = ("soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice")
# Profil dédié : la conversion fonctionne même si LibreOffice est déjà ouvert.
LIBREOFFICE_PROFILE = "file:///tmp/lo-dossier-pro"
MAX_TOTAL_PAGES = 30
MAX_EXAMPLE_PAGES = 3
TARGET_EXAMPLE_PAGES = 2
EXPECTED_EXAMPLE_COUNT = 11


@dataclass(frozen=True)
class Heading:
    level: int
    title: str
    page: int


@dataclass(frozen=True)
class ExampleSpan:
    title: str
    first_page: int
    pages: int


@dataclass
class TocEntry:
    title: str
    page_texts: list[etree._Element] = field(default_factory=list)


def find_soffice() -> str:
    for candidate in SOFFICE_CANDIDATES:
        found = shutil.which(candidate)
        if found:
            return found
        if Path(candidate).is_file():
            return candidate
    raise RuntimeError("LibreOffice (soffice) introuvable")


def convert(source: Path, fmt: str, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / f"{source.stem}.{fmt}"
    target.unlink(missing_ok=True)
    subprocess.run(
        [
            find_soffice(),
            "--headless",
            f"-env:UserInstallation={LIBREOFFICE_PROFILE}",
            "--convert-to",
            fmt,
            "--outdir",
            str(outdir),
            str(source),
        ],
        check=True,
        capture_output=True,
    )
    if not target.is_file():
        raise RuntimeError(f"conversion en {fmt} échouée pour {source.name}")
    return target


def normalize(title: str) -> str:
    decomposed = unicodedata.normalize("NFKD", title.replace("’", "'"))
    stripped = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(stripped.casefold().split())


def read_outline(pdf: Path) -> list[Heading]:
    reader = PdfReader(str(pdf))

    def walk(items, level: int):
        for item in items:
            if isinstance(item, list):
                yield from walk(item, level + 1)
            else:
                yield Heading(level, item.title, reader.get_destination_page_number(item) + 1)

    return list(walk(reader.outline, 0))


def page_count(pdf: Path) -> int:
    return len(PdfReader(str(pdf)).pages)


def read_toc(document) -> list[TocEntry]:
    """Entrées du sommaire : titre affiché et zones de texte du numéro de page (champ PAGEREF)."""
    entries: list[TocEntry] = []
    for paragraph in document.element.body.iter(qn("w:p")):
        instructions = "".join(t.text or "" for t in paragraph.iter(qn("w:instrText")))
        if "PAGEREF" not in instructions:
            continue
        entry = TocEntry(title="")
        title_parts: list[str] = []
        stack: list[dict] = []
        for run in paragraph.iter(qn("w:r")):
            char = run.find(qn("w:fldChar"))
            if char is not None:
                kind = char.get(qn("w:fldCharType"))
                if kind == "begin":
                    stack.append({"instr": "", "result": False})
                elif kind == "separate" and stack:
                    stack[-1]["result"] = True
                elif kind == "end" and stack:
                    stack.pop()
                continue
            instruction = run.find(qn("w:instrText"))
            if instruction is not None:
                if stack:
                    stack[-1]["instr"] += instruction.text or ""
                continue
            if stack and not stack[-1]["result"]:
                continue
            texts = run.findall(qn("w:t"))
            if stack and "PAGEREF" in stack[-1]["instr"]:
                entry.page_texts.extend(texts)
            else:
                title_parts.extend(t.text or "" for t in texts)
        entry.title = "".join(title_parts).strip()
        entries.append(entry)
    return entries


def toc_pages(document) -> list[str]:
    return ["".join(t.text or "" for t in entry.page_texts) for entry in read_toc(document)]


def update_toc(document, headings: list[Heading]) -> int:
    entries = read_toc(document)
    if len(entries) != len(headings):
        raise RuntimeError(f"sommaire : {len(entries)} entrées, PDF : {len(headings)} titres")
    changed = 0
    for entry, heading in zip(entries, headings):
        if normalize(entry.title) != normalize(heading.title):
            raise RuntimeError(f"sommaire désaligné : « {entry.title} » / « {heading.title} »")
        if not entry.page_texts:
            raise RuntimeError(f"sommaire : numéro de page introuvable pour « {entry.title} »")
        page = str(heading.page)
        current = "".join(t.text or "" for t in entry.page_texts)
        if current != page:
            changed += 1
        entry.page_texts[0].text = page
        for extra in entry.page_texts[1:]:
            extra.text = ""
    return changed


def example_spans(headings: list[Heading]) -> list[ExampleSpan]:
    """Chaque compétence (niveau 2) s'étend jusqu'à la compétence suivante ou au titre de niveau 0 suivant."""
    spans: list[ExampleSpan] = []
    for index, heading in enumerate(headings):
        if heading.level != 2:
            continue
        following = next((h for h in headings[index + 1 :] if h.level in (0, 2)), None)
        pages = following.page - heading.page if following is not None else 1
        spans.append(ExampleSpan(heading.title, heading.page, pages))
    return spans


def check_pagination(headings: list[Heading], total_pages: int) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if total_pages > MAX_TOTAL_PAGES:
        errors.append(f"{total_pages} pages (maximum {MAX_TOTAL_PAGES})")
    spans = example_spans(headings)
    if len(spans) != EXPECTED_EXAMPLE_COUNT:
        errors.append(f"{len(spans)} exemples trouvés dans le PDF ({EXPECTED_EXAMPLE_COUNT} attendus)")
    for span in spans:
        if span.pages > MAX_EXAMPLE_PAGES:
            errors.append(f"{span.title} : {span.pages} pages (maximum {MAX_EXAMPLE_PAGES})")
        elif span.pages > TARGET_EXAMPLE_PAGES:
            warnings.append(f"{span.title} : {span.pages} pages (objectif {TARGET_EXAMPLE_PAGES})")
    return errors, warnings


def render_pages(pdf: Path, outdir: Path, scale: float = 1.0) -> list[Path]:
    import pypdfium2 as pdfium

    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("page-*.png"):
        old.unlink()
    document = pdfium.PdfDocument(str(pdf))
    paths: list[Path] = []
    for index in range(len(document)):
        path = outdir / f"page-{index + 1:02d}.png"
        document[index].render(scale=scale).to_pil().save(path)
        paths.append(path)
    return paths
```

- [ ] **Step 4: Lancer les tests (succès attendu)**

Run: `cd docs/dossier-pro/outils && .venv/bin/pytest -q`
Expected: PASS (le test `soffice` s'exécute car LibreOffice est installé).

- [ ] **Step 5: Écrire `finalize_dp.py`**

```python
"""Génère le dossier complet (.docx, .pdf, .odt) avec sommaire à jour et contrôles de pagination."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from docx import Document

from build_dp import OUTPUT, build_from_repo
from dp_docx import TemplateError
from dp_markdown import ExampleError
from dp_pdf import (
    check_pagination,
    convert,
    example_spans,
    page_count,
    read_outline,
    render_pages,
    toc_pages,
    update_toc,
)


def finalize(strict: bool = False, pages: bool = False) -> int:
    try:
        warnings = build_from_repo(OUTPUT, strict=strict)
    except (ExampleError, TemplateError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        draft = convert(OUTPUT, "pdf", Path(tmp))
        headings = read_outline(draft)
    document = Document(str(OUTPUT))
    update_toc(document, headings)
    document.save(str(OUTPUT))

    pdf = convert(OUTPUT, "pdf", OUTPUT.parent)
    odt = convert(OUTPUT, "odt", OUTPUT.parent)
    final_headings = read_outline(pdf)
    errors, pagination_warnings = check_pagination(final_headings, page_count(pdf))
    if toc_pages(Document(str(OUTPUT))) != [str(h.page) for h in final_headings]:
        errors.append("sommaire décalé après la mise à jour : relancer la génération")

    print(f"{page_count(pdf)} pages — {OUTPUT.name}, {pdf.name}, {odt.name} dans {OUTPUT.parent}")
    for span in example_spans(final_headings):
        print(f"  p. {span.first_page:>2} ({span.pages} p.) {span.title}")
    for warning in warnings + pagination_warnings:
        print(f"Attention : {warning}")
    for error in errors:
        print(f"Erreur : {error}", file=sys.stderr)
    if pages:
        rendered = render_pages(pdf, OUTPUT.parent / "pages")
        print(f"{len(rendered)} pages rendues dans {OUTPUT.parent / 'pages'}")
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exige les 11 exemples")
    parser.add_argument("--pages", action="store_true", help="rend chaque page du PDF en PNG (dist/pages)")
    args = parser.parse_args(argv)
    return finalize(strict=args.strict, pages=args.pages)


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 6: Essai de bout en bout avec des exemples de test**

```bash
cd docs/dossier-pro/outils
mkdir -p ../exemples
.venv/bin/python -c "import sys; sys.path.insert(0, 'tests'); from conftest import write_examples; from pathlib import Path; write_examples(Path('../exemples'))"
.venv/bin/python finalize_dp.py --pages
rm ../exemples/at*.md
```

Expected : `docs/dossier-pro/dist/` contient `.docx`, `.pdf`, `.odt` et `pages/page-XX.png` ; la sortie liste 11 exemples d'1 page chacun ; seul avertissement : informations personnelles à compléter ; code 0. Lire `dist/pages/page-03.png` (sommaire : numéros cohérents) et `dist/pages/page-04.png` (exemple 1-1 rempli) pour contrôle visuel. Les fichiers temporaires `at*.md` sont supprimés avant le commit.

- [ ] **Step 7: Commit**

```bash
git add docs/dossier-pro/outils/dp_pdf.py docs/dossier-pro/outils/finalize_dp.py docs/dossier-pro/outils/tests/test_pdf.py
git commit -m "feat(dp): convert with LibreOffice, refresh table of contents and check pagination"
git push
```

---

## Règles communes aux tâches de rédaction (Tasks 4 à 6)

Chaque exemple est un fichier `docs/dossier-pro/exemples/<slug>.md` au format de Task 1. Avant d'écrire une phrase, vérifier le fait dans le dépôt (fichier, `git log`, test, document de `docs/dossier-pro/`). Ne jamais inventer : chiffre, date, outil ou fonctionnalité absents du dépôt.

- **En-tête** : `service:` décrit le cadre (ex. « Formation CDA — projet Guitar App, API FastAPI ») ; `du:` / `au:` = première et dernière date de travail sur le sujet, tirées de `git log --format='%ad %s' --date=short -- <fichiers>` et comprises entre 2026-02-09 et 2026-12-18.
- **Tâches (180 à 380 mots)** : 1 phrase de contexte (besoin), puis les tâches dans l'ordre réel, une difficulté rencontrée et sa résolution, le résultat vérifiable. Puces autorisées pour une liste de tâches. Citer 2 à 5 fichiers en `code`.
- **Moyens (40 à 160 mots)** : langages, bibliothèques et versions présentes dans `package.json` / `requirements.txt`, outils (Cursor, GitHub, Neon, Render, Vercel…), documentation consultée.
- **Avec qui (20 à 100 mots)** : appliquer la contrainte globale « Avec qui » en l'adaptant à l'exemple (ex. pour AT1-1 : « seul au début du projet »).
- **Informations complémentaires (0 à 120 mots)** : facultatif ; prolongement, limite assumée, renvoi à un document illustratif (« voir le document illustratif n° 2 »).
- Total ≤ 650 mots. Rédaction au « je », au présent ; jamais « nous ». Pas de copier-coller entre exemples : chaque exemple met en avant sa compétence.
- **Contrôles obligatoires après rédaction** :
  1. `cd docs/dossier-pro/outils && .venv/bin/python lint_examples.py` → chaque fichier de la tâche « OK ».
  2. `.venv/bin/python finalize_dp.py` → chaque exemple de la tâche tient en **2 pages** (sinon raccourcir) ; aucune erreur autre que les exemples non encore rédigés.
  3. Relire le texte comme un membre du jury : chaque affirmation est vérifiable, le vocabulaire est professionnel.
- Le rapport d'implémentation liste, pour chaque exemple, les faits utilisés et le fichier ou commit qui les prouve.

---

### Task 4: Rédaction des exemples de l'activité-type 1

**Files:**
- Create: `docs/dossier-pro/exemples/at1-1-environnement.md`
- Create: `docs/dossier-pro/exemples/at1-2-interfaces.md`
- Create: `docs/dossier-pro/exemples/at1-3-composants-metier.md`
- Create: `docs/dossier-pro/exemples/at1-4-gestion-projet.md`

**Interfaces:**
- Consumes (Tasks 1-3): format Markdown, `lint_examples.py`, `finalize_dp.py`.

- [ ] **Step 1: AT1-1 — Installer et configurer son environnement de travail** (`activite: 1`, `exemple: 1`)

Faits à vérifier et à exploiter :
- Monorepo `formation-fullstack` sur GitHub ; création de `semaine-02-guitar-app` avec Next.js 16 et pnpm le 2026-05-15 (`git log`), TypeScript, ESLint (`eslint.config.mjs`), `pnpm-workspace.yaml`.
- Base Neon + Prisma 7 (`prisma/schema.prisma`, `prisma.config.ts`, `lib/prisma.ts`), `DATABASE_URL` dans `.env` jamais commité, `.env.example` versionné (règle `.env` du `.gitignore`).
- API : environnement virtuel Python `semaine-03-guitar-api/.venv`, `requirements.txt`, `pytest.ini`, lancement local `uvicorn main:app --port 8000` ; variables `GUITAR_API_URL` / `NEXT_PUBLIC_GUITAR_API_URL` côté front.
- Difficulté : Next.js 16 comporte des changements incompatibles avec la documentation courante → lecture de la documentation embarquée `node_modules/next/dist/docs/` (règle de `AGENTS.md`).
- CI GitHub Actions ajoutée le 2026-07-18 (`.github/workflows/ci.yml`) qui reproduit l'environnement (Node 22, pnpm, Python).
- Période : du 2026-05-15 au 2026-07-18.
- « Avec qui » : seul au début du projet en TypeScript, puis assistant IA.

- [ ] **Step 2: AT1-2 — Développer des interfaces utilisateur** (`activite: 1`, `exemple: 2`)

Faits à vérifier et à exploiter :
- Manche interactif `components/FretBoard.tsx` / `FretCell.tsx` (clic sur une case = fondamentale), manche CAGED `CagedFretboard.tsx`, diagramme SVG `ChordDiagram.tsx`, couleurs par degré avec légende (`lib/degrees.ts`).
- Lecteur de progressions `components/ProgressionPlayer.tsx` : lecture/pause, tempo, temps par accord, boucle, métronome avec accent sur le premier temps, volumes séparés ; son via Web Audio (`lib/chord-audio.ts`) ; préférences persistées dans le `localStorage` avec `useSyncExternalStore` (`lib/playback-prefs.ts`).
- Thème clair/sombre (`lib/theme.ts`, `ThemeToggle.tsx`), interface bilingue FR/EN (`messages/fr.ts`, `messages/en.ts`, `LocaleProvider.tsx`), mise en page mobile (commit « improve mobile layout »), focus visible de la navigation (`HomeSectionNav.tsx`).
- Difficulté résolue : le réglage « temps par accord » écrasé par une lecture périmée des préférences, et le recentrage du lecteur après « Lire » (`ChordsPageClient.tsx`, `scrollIntoView`) ; tests Vitest de `lib/playback-prefs.ts`.
- Sécurité côté interface : React échappe les contenus affichés, aucun `dangerouslySetInnerHTML` ; formulaires de presets réservés à l'utilisateur connecté.
- Illustration : document illustratif n° 1 (capture de la page Accords).
- Période : du 2026-05-21 au 2026-12-06.

- [ ] **Step 3: AT1-3 — Développer des composants métier** (`activite: 1`, `exemple: 3`)

Faits à vérifier et à exploiter :
- API FastAPI `semaine-03-guitar-api` : `scales.py` (gammes), `caged.py` (formes CAGED), `harmonize.py` (harmonisation diatonique avec mode adapté), `degrees.py`, `recommend_fallback.py` (générateur de progressions à base de règles), `recommend_ai.py` + `llm_provider.py` (progressions par LLM Groq).
- Validation : modèles Pydantic des requêtes (`main.py` : `root_pc` 0–11, `chord_count` 3–8) et validation de la réponse du LLM avant usage ; correction du 2026-11-19 « require exact chord counts » ; transposition vers la tonique (commit du 2026-07-16).
- Repli sans IA si le fournisseur échoue (`OPENAI_FALLBACK`), secrets (`GROQ_API_KEY`) uniquement en variables d'environnement.
- Tests pytest par module (`tests/test_scales.py`, `test_caged.py`, `test_harmonize.py`, `test_recommend_fallback.py`…) ; compter le total avec `.venv/bin/pytest -q`.
- Période : du 2026-07-15 au 2026-11-19.

- [ ] **Step 4: AT1-4 — Contribuer à la gestion d'un projet informatique** (`activite: 1`, `exemple: 4`)

Faits à vérifier et à exploiter :
- Découpage en phases et sessions avec livrable déployé à chaque palier : `semaine-02-guitar-app/PLAN.md` (Phase 2, sessions A1, A2…), `semaine-03-guitar-api/PLAN-PHASE-3.md`, `PLAN-PHASE-4.md`.
- Démarche spécification → plan → implémentation par tâches avec revue de code : `docs/superpowers/specs/` et `docs/superpowers/plans/` (navigation de l'accueil, lecteur volumes/métronome, dossier professionnel).
- Commits conventionnels (`feat`, `fix`, `docs`, `ci`, `test`…) : compter les commits par projet avec `git log --oneline -- <dossier> | wc -l` ; suivi par cases à cocher dans les plans.
- Outils : GitHub, Cursor, Markdown, GitHub Actions comme garde-fou.
- Difficulté : prioriser sous contrainte de temps (ex. reporter shadcn/ui, noté dans `PLAN.md`).
- Période : du 2026-05-15 au 2026-12-06.

- [ ] **Step 5: Contrôles et commit**

Run: les 3 contrôles obligatoires des règles communes.

```bash
git add docs/dossier-pro/exemples/at1-*.md
git commit -m "docs(dp): write activity type 1 examples"
git push
```

---

### Task 5: Rédaction des exemples de l'activité-type 2

**Files:**
- Create: `docs/dossier-pro/exemples/at2-1-besoins-maquettes.md`
- Create: `docs/dossier-pro/exemples/at2-2-architecture.md`
- Create: `docs/dossier-pro/exemples/at2-3-base-de-donnees.md`
- Create: `docs/dossier-pro/exemples/at2-4-acces-donnees.md`

**Interfaces:**
- Consumes (Tasks 1-3): format Markdown, `lint_examples.py`, `finalize_dp.py`.

- [ ] **Step 1: AT2-1 — Analyser les besoins et maquetter une application** (`activite: 2`, `exemple: 1`)

Faits à vérifier et à exploiter (`docs/dossier-pro/conception/besoins.md`) :
- Persona (guitariste débutant ou intermédiaire), user stories au format « En tant que… je veux… afin de… » avec critères d'acceptation, priorisation.
- Maquettes fil de fer des pages Gammes, Accords et du lecteur réalisées par le candidat dans Figma ou Excalidraw à partir de la trame de `besoins.md` : les décrire comme réalisées par le candidat et signaler dans le rapport que leur export PNG doit exister avant l'examen.
- Lien besoins → fonctionnalités livrées (ex. user story du lecteur → `ProgressionPlayer.tsx`).
- Période : du 2026-05-15 au 2026-12-06 (vérifier les dates de `besoins.md` et des premiers commits).

- [ ] **Step 2: AT2-2 — Définir l'architecture logicielle d'une application** (`activite: 2`, `exemple: 2`)

Faits à vérifier et à exploiter (`docs/dossier-pro/conception/architecture.md`, `securite.md`) :
- Architecture en couches : front Next.js sur Vercel (composants serveur, server actions, Auth.js), API métier FastAPI sur Render, PostgreSQL Neon, cache Redis Upstash, LLM Groq, Google OAuth.
- Choix justifiés : logique musicale isolée en Python et testable, appels directs du navigateur à l'API via `NEXT_PUBLIC_GUITAR_API_URL`, CORS restreint, sessions en base, secrets en variables d'environnement, limitation d'appels sur `/recommend/chords`.
- Document illustratif n° 2 (schéma d'architecture).
- Période : du 2026-07-15 au 2026-12-06.

- [ ] **Step 3: AT2-3 — Concevoir et mettre en place une base de données relationnelle** (`activite: 2`, `exemple: 3`)

Faits à vérifier et à exploiter (`docs/dossier-pro/conception/bdd.md`, `prisma/schema.prisma`, `prisma/migrations/0_init/`) :
- MCD Merise (document illustratif n° 3), MLD, passage MCD → MLD (association (0,n)–(1,1) → clé étrangère `user_id`).
- Choix : suppression en cascade, email unique, identifiants cuid, colonne JSON `chords`, table unique Preset discriminée par `type`.
- Mise en place : Neon, Prisma 7, passage de `db push` à des migrations versionnées avec la migration de référence `0_init`, contrôle d'écart `prisma migrate diff` (aucun écart), test sur une branche Neon avant la production.
- Période : du 2026-06-16 au 2026-12-06.

- [ ] **Step 4: AT2-4 — Développer des composants d'accès aux données SQL et NoSQL** (`activite: 2`, `exemple: 4`)

Faits à vérifier et à exploiter :
- SQL : server actions `app/actions/presets.ts` (création, suppression filtrée sur `{ id, userId }`, `requireUserId`), validation Zod `lib/preset-schema.ts`, lecture des presets de l'utilisateur dans les composants serveur (`app/page.tsx`, `app/chords/page.tsx`).
- NoSQL : `semaine-03-guitar-api/cache.py` (Upstash Redis via API REST, clé `progressions:v1:…`, durée de vie 24 h, repli en mémoire avec avertissement, erreurs Redis journalisées sans bloquer la requête) ; seule une absence en cache consomme le quota d'appels IA.
- Tests : `tests/test_cache.py`, `tests/unit/preset-schema.test.ts`.
- Période : du 2026-07-10 au 2026-12-06.

- [ ] **Step 5: Contrôles et commit**

Run: les 3 contrôles obligatoires des règles communes.

```bash
git add docs/dossier-pro/exemples/at2-*.md
git commit -m "docs(dp): write activity type 2 examples"
git push
```

---

### Task 6: Rédaction des exemples de l'activité-type 3

**Files:**
- Create: `docs/dossier-pro/exemples/at3-1-tests.md`
- Create: `docs/dossier-pro/exemples/at3-2-documentation-deploiement.md`
- Create: `docs/dossier-pro/exemples/at3-3-devops.md`

**Interfaces:**
- Consumes (Tasks 1-3): format Markdown, `lint_examples.py`, `finalize_dp.py`.

- [ ] **Step 1: AT3-1 — Préparer et exécuter les plans de tests d'une application** (`activite: 3`, `exemple: 1`)

Faits à vérifier et à exploiter :
- Plan de tests à plusieurs niveaux : pytest pour l'API, Vitest pour le front (`tests/unit/`), Playwright de bout en bout en local (`tests/e2e/playback.spec.ts`), cahier de recettes `docs/dossier-pro/tests/cahier-recettes.md` (scénario, attendu, obtenu ; cas automatisés et manuels).
- Recompter les tests : `semaine-03-guitar-api/.venv/bin/pytest -q`, `cd semaine-02-guitar-app && pnpm test`.
- Démarche TDD (test qui échoue, puis code) et anomalies révélées par les tests et la revue : contournement de la limitation d'appels par un `X-Forwarded-For` falsifié, consommation du quota par les réponses en cache (commits du 2026-12-06).
- Exécution automatique en CI (`.github/workflows/ci.yml`).
- Période : du 2026-07-15 au 2026-12-06.

- [ ] **Step 2: AT3-2 — Préparer et documenter le déploiement d'une application** (`activite: 3`, `exemple: 2`)

Faits à vérifier et à exploiter :
- `semaine-03-guitar-api/DEPLOY-GROQ.md` (réglages Render, variables d'environnement, Upstash, variables Vercel), `Dockerfile` (image `python:3.12-slim`, port `PORT`), `Procfile`, `fly.toml`, fichiers `.env.example` du front et de l'API, README.
- Secrets jamais commités, point de contrôle `/health`, démarrage à froid de l'offre gratuite (30 à 60 s), procédure de migration de base documentée dans `bdd.md`.
- Période : du 2026-07-15 au 2026-12-06.

- [ ] **Step 3: AT3-3 — Contribuer à la mise en production dans une démarche DevOps** (`activite: 3`, `exemple: 3`)

Faits à vérifier et à exploiter :
- Intégration continue GitHub Actions (`.github/workflows/ci.yml`, ajoutée le 2026-07-18) : job API (pytest) et job front (`pnpm install --frozen-lockfile`, vérification de types, Vitest), sur chaque push sur `main` et chaque pull request.
- Déploiement continu : Vercel pour le front (répertoire racine `semaine-02-guitar-app`), Render pour l'API ; prévisualisations Vercel autorisées par CORS (commit du 2026-08-28).
- Migration de l'hébergement de l'API de Railway vers Render : vérifier les traces dans `PLAN-PHASE-3.md`, `PLAN-PHASE-4.md` et le commit `d5de8f5` avant de la décrire ; ne rien affirmer qui n'y figure pas.
- Exploitation : `/health`, journaux Render, avertissement journalisé si Upstash n'est pas configuré.
- Période : du 2026-07-18 au 2026-12-06.

- [ ] **Step 4: Contrôles et commit**

Run: les 3 contrôles obligatoires des règles communes.

```bash
git add docs/dossier-pro/exemples/at3-*.md
git commit -m "docs(dp): write activity type 3 examples"
git push
```

---

### Task 7: Génération finale, contrôle visuel et mode d'emploi

**Files:**
- Create: `docs/dossier-pro/README.md`
- Modify (si le contrôle visuel l'exige) : `docs/dossier-pro/exemples/*.md`, `docs/dossier-pro/dp.json`

**Interfaces:**
- Consumes: `finalize_dp.py --strict --pages`, `lint_examples.py`.

- [ ] **Step 1: Génération stricte**

Run:

```bash
cd docs/dossier-pro/outils && .venv/bin/python lint_examples.py && .venv/bin/python finalize_dp.py --strict --pages
```

Expected : 11 exemples OK ; 30 pages au plus ; aucun exemple au-delà de 3 pages (objectif 2) ; seul avertissement : informations personnelles à compléter ; code 0.

- [ ] **Step 2: Contrôle visuel page par page**

Lire chaque image `docs/dossier-pro/dist/pages/page-XX.png` et vérifier :
- page de garde : titre « Concepteur Développeur d'Applications », case « Parcours de formation » cochée ;
- sommaire : numéros de page égaux aux pages réelles ;
- chaque exemple : texte dans les encadrés, sans texte d'aide gris ni surlignage bleu, organisme « C2RT », service et dates renseignés, aucune coupure disgracieuse (titre de rubrique isolé en bas de page) ;
- documents illustratifs : 3 images lisibles avec leur titre.

Corriger les exemples trop longs ou mal coupés, puis relancer le Step 1.

- [ ] **Step 3: Écrire `docs/dossier-pro/README.md`**

```markdown
# Dossier professionnel CDA

Génération du dossier professionnel (DP) à partir du modèle officiel et des exemples rédigés en Markdown.

## Contenu

- `modele/dossier-professionnel-cda.docx` : modèle officiel vierge (non modifié).
- `exemples/` : les 11 exemples de pratique professionnelle (un fichier par compétence).
- `conception/`, `tests/` : documents de conception et cahier de recettes cités dans les exemples.
- `dp.json` : titre visé, organisme et documents illustratifs.
- `outils/` : génération et contrôles (Python, LibreOffice).

## Générer le dossier

```bash
cd docs/dossier-pro/outils
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # première fois
.venv/bin/python lint_examples.py                                     # règles de rédaction
.venv/bin/python finalize_dp.py --strict --pages                     # .docx, .pdf, .odt dans dist/
.venv/bin/pytest -q                                                   # tests de l'outillage
```

Le script remplit uniquement les champs de saisie du modèle, met à jour les numéros de page du sommaire à partir du PDF et vérifie la pagination (3 pages au plus par exemple, 30 pages au plus au total).

## À compléter par le candidat

1. Copier `candidat.example.json` en `candidat.local.json` (ignoré par Git) et renseigner nom, adresse, ville et date de signature, puis relancer `finalize_dp.py`.
2. Ouvrir `dist/dossier-professionnel-cda.odt` dans LibreOffice, insérer la signature dans la déclaration sur l'honneur, puis exporter en PDF.
3. Relire chaque exemple : chaque phrase doit pouvoir être expliquée à l'oral.
```

- [ ] **Step 4: Commit**

```bash
git add docs/dossier-pro/README.md docs/dossier-pro/exemples docs/dossier-pro/dp.json
git commit -m "docs(dp): add professional dossier generation guide"
git push
```

---

## Plan suivant

Diaporama de soutenance (`.pptx` puis `.odp`, environ 25 diapositives et notes du présentateur) et fiches de préparation de l'oral, à partir des exemples rédigés ici.
