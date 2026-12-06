"""Moteur du diaporama : nom local, notes, format 16:9."""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Inches, Pt

from contenu import SLIDES
from deck import Slide, build_pptx, candidate_label

ACCENT = RGBColor(0xE8, 0xA5, 0x4B)
INK = RGBColor(0x12, 0x10, 0x0E)

FORBIDDEN = ("sans assistance", "33 exécutions", "plusieurs fois par jour",
             "j'utilise MongoDB", "hébergée sur Railway", "voici mes maquettes",
             "bloque le déploiement")
REQUIRED = ("C2RT", "CAGED", "première forme normale", "X-Forwarded-For",
            "65", "34", "Groq", "ne bloque pas")


def test_candidate_label_without_file(tmp_path):
    assert candidate_label(tmp_path / "absent.json") == "Candidat"


def test_candidate_label_reads_local_json(tmp_path):
    p = tmp_path / "c.json"
    p.write_text('{"prenom": "Ada", "nom_usage": "Lovelace"}', encoding="utf-8")
    assert candidate_label(p) == "Ada Lovelace"


def test_candidate_label_empty_or_unreadable(tmp_path):
    empty = tmp_path / "empty.json"
    empty.write_text('{"prenom": "  ", "nom_usage": ""}', encoding="utf-8")
    broken = tmp_path / "broken.json"
    broken.write_text("{", encoding="utf-8")
    one = tmp_path / "one.json"
    one.write_text('{"prenom": "Ada", "nom_usage": ""}', encoding="utf-8")
    assert candidate_label(empty) == "Candidat"
    assert candidate_label(broken) == "Candidat"
    assert candidate_label(one) == "Ada"


def test_build_pptx_writes_notes_and_dark_slide(tmp_path):
    dest = tmp_path / "deck.pptx"
    build_pptx([Slide(kind="title", kicker="C2RT", title="Guitar App",
                      subtitle="Soutenance CDA", notes="Bonjour, je présente Guitar App.")], dest, None)
    prs = Presentation(dest)
    assert len(prs.slides) == 1
    assert "Guitar App" in prs.slides[0].notes_slide.notes_text_frame.text
    assert prs.slide_width > prs.slide_height


def test_widescreen_dark_theme_footer_and_candidate(tmp_path):
    dest = tmp_path / "deck.pptx"
    build_pptx(
        [Slide(kind="title", kicker="C2RT", title="Guitar App", subtitle="Soutenance CDA", notes="Note.")],
        dest,
        None,
    )
    prs = Presentation(dest)
    assert prs.slide_width == Inches(13.333333333333334)
    assert prs.slide_height == Inches(7.5)
    slide = prs.slides[0]
    assert slide.background.fill.fore_color.rgb == INK
    blob = _slide_text(slide)
    assert "Soutenance CDA — Guitar App" in blob
    assert "Candidat" in blob
    assert "1" in blob
    bar = _accent_bar(slide)
    assert bar.height == Emu(8 * 914400 // 96)
    title_size = _font_size(slide, "Guitar App")
    assert title_size == Pt(44)


def test_bullets_steps_code_and_missing_image(tmp_path):
    dest = tmp_path / "deck.pptx"
    bullets = tuple(f"Puce {index}" for index in range(1, 10))
    build_pptx(
        [
            Slide(kind="bullets", title="Puces", bullets=bullets, notes="Notes puces."),
            Slide(kind="steps", title="Étapes", bullets=("Ouvrir", "Jouer"), notes="Notes étapes."),
            Slide(kind="code", title="Code", code="delta = 1\n", caption="Légende", notes="Notes code."),
        ],
        dest,
        None,
    )
    prs = Presentation(dest)
    assert len(prs.slides) == 3
    bullet_slide = _slide_text(prs.slides[0])
    assert "Puce 8" in bullet_slide
    assert "Puce 9" not in bullet_slide
    assert _font_size(prs.slides[0], "Puces") == Pt(32)
    steps = _slide_text(prs.slides[1])
    assert "1." in steps and "Ouvrir" in steps
    assert "2." in steps and "Jouer" in steps
    code_slide = prs.slides[2]
    assert "delta = 1" in _slide_text(code_slide)
    assert _font_name(code_slide, "delta = 1") == "Liberation Mono"
    missing = tmp_path / "missing.pptx"
    try:
        build_pptx(
            [Slide(kind="split", title="Image", image="docs/introuvable.png", notes="x")],
            missing,
            None,
        )
    except FileNotFoundError as exc:
        assert "docs/introuvable.png" in str(exc)
    else:
        raise AssertionError("une image absente doit lever FileNotFoundError")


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


def _slide_text(slide) -> str:
    parts: list[str] = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            parts.append(shape.text_frame.text)
    return "\n".join(parts)


def _font_size(slide, snippet: str):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                if snippet in run.text:
                    return run.font.size
    return None


def _font_name(slide, snippet: str):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                if snippet in run.text:
                    return run.font.name
    return None


def _accent_bar(slide):
    matches = []
    for shape in slide.shapes:
        try:
            color = shape.fill.fore_color.rgb
        except (AttributeError, TypeError, ValueError):
            continue
        if color == ACCENT and shape.height == Emu(8 * 914400 // 96) and shape.top == 0:
            matches.append(shape)
    assert matches, "bandeau accent absent"
    return matches[0]
