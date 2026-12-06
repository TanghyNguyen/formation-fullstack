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
