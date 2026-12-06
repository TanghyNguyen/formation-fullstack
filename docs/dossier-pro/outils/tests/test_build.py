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
    assert fonts.get(qn("w:ascii")) == "Courier New"
    assert "Cliquez" not in text_of(sdt)


def test_build_removes_placeholder_look_from_activity_titles(tmp_path, config):
    output = tmp_path / "dp.docx"
    build(TEMPLATE, load_examples(write_examples(tmp_path / "exemples")), config, {}, output, ROOT)

    slots = find_example_slots(Document(str(output)))
    for key in ALL_KEYS:
        titre = slots[key].titre
        assert "APPLICATION" in text_of(titre).upper()
        assert PLACEHOLDER_STYLE not in [s.get(qn("w:val")) for s in titre.iter(qn("w:rStyle"))]
        assert not list(titre.iter(qn("w:shd")))


def test_build_keeps_illustration_titles_with_their_picture(tmp_path, config):
    output = tmp_path / "dp.docx"
    build(TEMPLATE, load_examples(write_examples(tmp_path / "exemples")), config, {}, output, ROOT)

    for title, _ in find_illustration_slots(Document(str(output))):
        for paragraph in title.iter(qn("w:p")):
            assert paragraph.find(qn("w:pPr")).find(qn("w:keepNext")) is not None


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
