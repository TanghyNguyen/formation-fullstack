"""Construction du diaporama : diapositives typées, nom local, fichier .pptx."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from theme import (
    ACCENT,
    ACCENT_BAR,
    BLANK_LAYOUT,
    BODY_PT,
    CAPTION_PT,
    CODE_PT,
    CONTENT_BOTTOM,
    FONT,
    FOOTER_HEIGHT,
    FOOTER_LABEL,
    FOOTER_PT,
    FOOTER_TOP,
    HEADING_PT,
    INK,
    KICKER_PT,
    MARGIN_X,
    MAX_BULLETS,
    MONO,
    MUTED,
    NAME_PT,
    PANEL,
    SLIDE_HEIGHT,
    SLIDE_WIDTH,
    SPLIT_GAP,
    SPLIT_IMAGE_WIDTH,
    SPLIT_TEXT_WIDTH,
    TEXT,
    TEXT_WIDTH,
    TITLE_PT,
)

KINDS = frozenset({"title", "bullets", "split", "code", "steps", "close"})
RunSpec = tuple[str, object, str, bool]
ParagraphSpec = tuple[tuple[RunSpec, ...], Pt, Pt]


@dataclass(frozen=True)
class Slide:
    """Une diapositive. `image` est un chemin relatif à la racine du dépôt."""

    kind: str
    title: str
    kicker: str = ""
    subtitle: str = ""
    bullets: tuple[str, ...] = ()
    notes: str = ""
    image: str | None = None
    code: str = ""
    caption: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "bullets", tuple(self.bullets))


def candidate_label(path) -> str:
    """Prénom et nom d'usage, ou « Candidat » si le fichier est inutilisable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError):
        return "Candidat"
    if not isinstance(data, dict):
        return "Candidat"
    parts = [_clean_name(data.get("prenom")), _clean_name(data.get("nom_usage"))]
    label = " ".join(part for part in parts if part)
    return label or "Candidat"


def build_pptx(slides, dest, candidat_path) -> Path:
    """Écrit un .pptx 16:9. `candidat_path` vaut None si aucun fichier local."""
    destination = Path(dest)
    destination.parent.mkdir(parents=True, exist_ok=True)
    label = "Candidat" if candidat_path is None else candidate_label(candidat_path)
    presentation = Presentation()
    presentation.slide_width = SLIDE_WIDTH
    presentation.slide_height = SLIDE_HEIGHT
    layout = presentation.slide_layouts[BLANK_LAYOUT]
    for index, spec in enumerate(slides, start=1):
        if spec.kind not in KINDS:
            raise ValueError(f"type de diapositive inconnu : {spec.kind}")
        slide = presentation.slides.add_slide(layout)
        _paint(slide, spec, index, label)
    presentation.save(destination)
    return destination


def _clean_name(value) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())


def _repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / ".git").exists():
            return parent
    raise FileNotFoundError("racine du dépôt introuvable")


def _resolve_image(relative: str) -> Path:
    path = Path(relative)
    resolved = path if path.is_absolute() else _repo_root() / path
    if not resolved.is_file():
        raise FileNotFoundError(f"image introuvable : {relative}")
    return resolved


def _paint(slide, spec: Slide, number: int, label: str) -> None:
    _set_background(slide)
    _add_accent_bar(slide)
    if spec.kind in {"title", "close"}:
        _add_cover(slide, spec, label)
    else:
        top = _add_heading(slide, spec, _body_width(spec))
        _add_body(slide, spec, top)
    _add_footer(slide, number)
    slide.notes_slide.notes_text_frame.text = spec.notes


def _body_width(spec: Slide):
    if spec.kind == "split":
        return SPLIT_TEXT_WIDTH
    return TEXT_WIDTH


def _set_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = INK


def _add_accent_bar(slide) -> None:
    _rect(slide, Emu(0), Emu(0), SLIDE_WIDTH, ACCENT_BAR, ACCENT)


def _rect(slide, left, top, width, height, color) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def _add_cover(slide, spec: Slide, label: str) -> None:
    paragraphs: list[ParagraphSpec] = []
    if spec.kicker:
        paragraphs.append((((spec.kicker, ACCENT, FONT, True),), KICKER_PT, Pt(10)))
    paragraphs.append((((spec.title, TEXT, FONT, True),), TITLE_PT, Pt(12)))
    if spec.subtitle:
        paragraphs.append((((spec.subtitle, MUTED, FONT, False),), BODY_PT, Pt(14)))
    if spec.kind == "title":
        paragraphs.append((((label, ACCENT, FONT, False),), NAME_PT, Pt(0)))
    _textbox(
        slide,
        MARGIN_X,
        Inches(1.85),
        TEXT_WIDTH,
        Inches(4.4),
        paragraphs,
        align=PP_ALIGN.LEFT,
        line_spacing=1.0,
    )


def _add_heading(slide, spec: Slide, width):
    y = Inches(0.28)
    if spec.kicker:
        _textbox(
            slide,
            MARGIN_X,
            y,
            width,
            Inches(0.34),
            [(((spec.kicker, ACCENT, FONT, True),), KICKER_PT, Pt(0))],
            line_spacing=1.0,
        )
        y = Inches(0.64)
    _textbox(
        slide,
        MARGIN_X,
        y,
        width,
        Inches(1.05),
        [(((spec.title, TEXT, FONT, True),), HEADING_PT, Pt(0))],
        line_spacing=1.0,
    )
    return y + Inches(1.12)


def _add_body(slide, spec: Slide, top) -> None:
    if spec.kind == "code":
        _add_code(slide, spec, top)
        return
    if spec.kind == "split":
        _add_list(slide, spec, SPLIT_TEXT_WIDTH, top, numbered=False)
        _add_image(slide, spec, top)
        return
    width = TEXT_WIDTH
    _add_list(slide, spec, width, top, numbered=spec.kind == "steps")


def _add_list(slide, spec: Slide, width, top, numbered: bool) -> None:
    items = tuple(spec.bullets[:MAX_BULLETS])
    if not items:
        return
    paragraphs = []
    for index, item in enumerate(items, start=1):
        marker = f"{index}.  " if numbered else "•  "
        runs = ((marker, ACCENT, FONT, True), (item, TEXT, FONT, False))
        paragraphs.append((runs, BODY_PT, Pt(12)))
    _textbox(
        slide,
        MARGIN_X,
        top,
        width,
        CONTENT_BOTTOM - top,
        paragraphs,
        line_spacing=1.15,
    )


def _add_image(slide, spec: Slide, top) -> None:
    if not spec.image:
        return
    path = _resolve_image(spec.image)
    frame_left = MARGIN_X + SPLIT_TEXT_WIDTH + SPLIT_GAP
    frame_height = CONTENT_BOTTOM - top
    left, image_top, width, height = _fitted_box(
        path, frame_left, top, SPLIT_IMAGE_WIDTH, frame_height
    )
    slide.shapes.add_picture(str(path), left, image_top, width, height)


def _fitted_box(path: Path, frame_left, frame_top, frame_width, frame_height):
    with Image.open(path) as image:
        pixel_w, pixel_h = image.size
    if pixel_w <= 0 or pixel_h <= 0:
        return frame_left, frame_top, frame_width, frame_height
    scale = min(int(frame_width) / pixel_w, int(frame_height) / pixel_h)
    width = max(1, int(pixel_w * scale))
    height = max(1, int(pixel_h * scale))
    left = int(frame_left) + (int(frame_width) - width) // 2
    return left, int(frame_top), width, height


def _add_code(slide, spec: Slide, top) -> None:
    y = top
    if spec.caption:
        _textbox(
            slide,
            MARGIN_X,
            y,
            TEXT_WIDTH,
            Inches(0.36),
            [(((spec.caption, MUTED, FONT, False),), CAPTION_PT, Pt(0))],
            line_spacing=1.0,
        )
        y = y + Inches(0.4)
    pad = Inches(0.18)
    line_count = max(1, len(spec.code.splitlines()))
    line_box = int(int(CODE_PT) * 1.15)
    needed = line_box * line_count + int(pad) * 2
    height = min(CONTENT_BOTTOM - y, needed)
    _rect(slide, MARGIN_X, y, TEXT_WIDTH, height, PANEL)
    lines = spec.code.splitlines() or ("",)
    paragraphs = [
        ((((line if line else " ", TEXT, MONO, False),), CODE_PT, Pt(0)))
        for line in lines
    ]
    _textbox(
        slide,
        MARGIN_X + pad,
        y + pad,
        TEXT_WIDTH - pad * 2,
        height - pad * 2,
        paragraphs,
        line_spacing=1.05,
    )


def _add_footer(slide, number: int) -> None:
    _textbox(
        slide,
        MARGIN_X,
        FOOTER_TOP,
        Inches(9.2),
        FOOTER_HEIGHT,
        [(((FOOTER_LABEL, MUTED, FONT, False),), FOOTER_PT, Pt(0))],
        line_spacing=1.0,
    )
    _textbox(
        slide,
        Inches(10.3),
        FOOTER_TOP,
        Inches(2.533333333333334),
        FOOTER_HEIGHT,
        [(((str(number), MUTED, FONT, False),), FOOTER_PT, Pt(0))],
        align=PP_ALIGN.RIGHT,
        line_spacing=1.0,
    )


def _textbox(slide, left, top, width, height, paragraphs, *, align=PP_ALIGN.LEFT, line_spacing=1.15):
    shape = slide.shapes.add_textbox(left, top, width, height)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    for index, (runs, size, space_after) in enumerate(paragraphs):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_before = Pt(0)
        paragraph.space_after = space_after
        paragraph.line_spacing = line_spacing
        for text, color, font_name, bold in runs:
            run = paragraph.add_run()
            run.text = text
            run.font.size = size
            run.font.bold = bold
            run.font.italic = False
            run.font.color.rgb = color
            _apply_typeface(run, font_name)
    return shape


def _apply_typeface(run, name: str) -> None:
    run.font.name = name
    properties = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        element = properties.find(qn(f"a:{tag}"))
        if element is None:
            element = etree.SubElement(properties, qn(f"a:{tag}"))
        element.set("typeface", name)
