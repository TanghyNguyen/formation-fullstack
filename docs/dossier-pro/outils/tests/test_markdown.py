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


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("## Moyens", "### Moyens", r"ligne 15 « ### Moyens » : titre non supporté"),
        ("## Moyens", "# Moyens", r"ligne 15 « # Moyens » : titre non supporté"),
        ("- Je teste.", "1. Je teste.", r"ligne 13 « 1\. Je teste\. » : liste numérotée non supportée : utiliser « - »"),
        ("- Je teste.", "2) Je teste.", r"ligne 13 .* liste numérotée non supportée"),
        ("- Je teste.", "* Je teste.", r"ligne 13 .* puce « \* » non supportée : utiliser « - »"),
        ("- Je teste.", "+ Je teste.", r"ligne 13 .* puce « \+ » non supportée : utiliser « - »"),
        ("- Je teste.", "– Je teste.", r"ligne 13 .* puce « – » non supportée : utiliser « - »"),
        ("- Je teste.", "— Je teste.", r"ligne 13 .* puce « — » non supportée : utiliser « - »"),
        ("React 19.", "React 19.\n\n---", r"ligne 18 « --- » : ligne horizontale non supportée"),
        ("sur deux lignes.", "sur **deux lignes.", r"ligne 9 .* « \*\* » non fermé"),
        ("sur deux lignes.", "sur `deux lignes.", r"ligne 9 .* « ` » non fermé"),
        ("React 19.", "React *19*.", r"ligne 16 « React .* » : mise en forme non supportée : seuls \*\*gras\*\* et `code` sont pris en charge"),
        ("React 19.", "React __19__.", r"ligne 16 « React .* » : mise en forme non supportée : seuls \*\*gras\*\* et `code` sont pris en charge"),
        ("React 19.", "React _19_.", r"ligne 16 « React .* » : mise en forme non supportée : seuls \*\*gras\*\* et `code` sont pris en charge"),
    ],
)
def test_parse_example_rejects_unsupported_markdown(old, new, message):
    with pytest.raises(ExampleError, match=r"^x : " + message):
        parse_example(VALID.replace(old, new), "x")


def test_code_inside_bold_is_rejected():
    text = VALID.replace("le **manche interactif**", "le **manche `FretBoard`**")
    with pytest.raises(ExampleError, match=r"^x : ligne 9 .* : code dans du gras non supporté"):
        parse_example(text, "x")


def test_unsupported_formatting_message_hints_at_code_for_file_names():
    with pytest.raises(ExampleError, match=r"\(mettre les noms de fichiers entre ` `\)$"):
        parse_example(VALID.replace("React 19.", "Le fichier __init__.py."), "x")


@pytest.mark.parametrize("second_line", ["— comme prévu — sur deux lignes.", "2026. Ensuite sur deux lignes.", "#12 sur deux lignes."])
def test_wrapped_paragraph_lines_skip_line_start_checks(second_line):
    text = VALID.replace("sur deux lignes.", second_line)
    taches = parse_example(text, "x").sections["taches"]
    assert taches[0].spans[-1] == Span(" " + second_line)


def test_hash_without_space_starts_a_paragraph():
    text = VALID.replace("React 19.", "#12 React 19.")
    assert parse_example(text, "x").sections["moyens"][0] == Block((Span("#12 React 19."),))


def test_line_start_checks_apply_after_a_bullet():
    with pytest.raises(ExampleError, match="liste numérotée non supportée"):
        parse_example(VALID.replace("- Je teste.", "- Je teste.\n1. Puis."), "x")


def test_tab_indented_line_continues_previous_bullet():
    text = VALID.replace("- Je teste.", "- Je teste\n\tpuis je livre.")
    taches = parse_example(text, "x").sections["taches"]
    assert taches[2] == Block((Span("Je teste puis je livre."),), bullet=True)


def test_bold_split_across_paragraph_lines_is_balanced():
    text = VALID.replace("le **manche interactif**\nsur", "le **manche\ninteractif** sur")
    taches = parse_example(text, "x").sections["taches"]
    assert taches[0].spans[1] == Span("manche interactif", bold=True)


def test_snake_case_and_emphasis_inside_code_are_allowed():
    text = VALID.replace("React 19.", "Le fichier mon_module et `__init__.py` ou `*.tsx`.")
    assert parse_example(text, "x").sections["moyens"]


def test_indented_line_continues_previous_bullet():
    text = VALID.replace("- Je crée `FretBoard.tsx`.", "- Je crée `FretBoard.tsx`\n  pour le manche.")
    taches = parse_example(text, "x").sections["taches"]

    assert taches[1] == Block(
        (Span("Je crée "), Span("FretBoard.tsx", code=True), Span(" pour le manche.")), bullet=True
    )
    assert taches[2] == Block((Span("Je teste."),), bullet=True)


def test_unindented_line_after_bullet_starts_paragraph():
    text = VALID.replace("- Je teste.", "- Je teste.\nPuis je livre.")
    taches = parse_example(text, "x").sections["taches"]

    assert taches[2] == Block((Span("Je teste."),), bullet=True)
    assert taches[3] == Block((Span("Puis je livre."),))


def test_crlf_and_bom_are_accepted():
    example = parse_example("\ufeff" + VALID.replace("\n", "\r\n"), "x")
    assert example.sections["taches"][2] == Block((Span("Je teste."),), bullet=True)


def test_heading_titles_are_nfc_normalized():
    text = VALID.replace("## Tâches", "## Ta\u0302ches")
    assert "taches" in parse_example(text, "x").sections


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (VALID.replace("## Moyens\nReact 19.\n", "## Moyens\n\n"), "section « Moyens » vide"),
        (VALID.replace("Rien.\n", ""), "section « Informations complémentaires » vide"),
        (VALID + "\n## Moyens\nEncore.\n", "section « Moyens » en double"),
        (VALID.replace("exemple: 2\n", "exemple: 2\nexemple: 3\n"), "champ « exemple » en double"),
        (VALID.replace("exemple: 2\n", "exemple 2\n"), "ligne d'en-tête invalide « exemple 2 »"),
        (VALID.replace("activite: 1", "activite: un"), "en-tête invalide"),
    ],
)
def test_parse_example_reports_clear_structure_errors(text, message):
    with pytest.raises(ExampleError, match=message):
        parse_example(text, "x")


def test_parse_inline_handles_mixed_bold_and_code():
    assert parse_inline("Le **gras** puis `code` fin") == (
        Span("Le "),
        Span("gras", bold=True),
        Span(" puis "),
        Span("code", code=True),
        Span(" fin"),
    )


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
