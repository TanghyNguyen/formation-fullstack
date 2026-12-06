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
CODE_FONT = "Courier New"


class TemplateError(RuntimeError):
    """Le modèle ne correspond pas à la structure attendue."""


@dataclass
class ExampleSlots:
    titre: etree._Element | None = None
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
            elif current is not None and current.titre is None:
                current.titre = next(element.iter(qn("w:sdt")), None)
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
        fields = (slot.titre, slot.taches, slot.moyens, slot.avec_qui, slot.complements, slot.organisme, slot.service)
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


def clear_prefilled_look(sdt: etree._Element) -> None:
    """Retire l'aspect « texte d'aide » (gris, surligné) d'un champ déjà rempli par le modèle."""
    looks_like_help = [
        style.getparent() for style in sdt.iter(qn("w:rStyle")) if style.get(qn("w:val")) == PLACEHOLDER_STYLE
    ]
    for rpr in looks_like_help:
        for child in list(rpr):
            if _local(child) in ("rStyle", "color", "shd"):
                rpr.remove(child)


def keep_with_next(sdt: etree._Element) -> None:
    for paragraph in sdt.iter(qn("w:p")):
        properties = paragraph.find(qn("w:pPr"))
        if properties is None:
            properties = OxmlElement("w:pPr")
            paragraph.insert(0, properties)
        if properties.find(qn("w:keepNext")) is None:
            leading = sum(1 for child in properties if _local(child) in ("pStyle", "keepNext"))
            properties.insert(leading, OxmlElement("w:keepNext"))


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
