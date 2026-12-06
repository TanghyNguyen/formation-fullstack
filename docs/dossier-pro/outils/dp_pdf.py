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
CONVERSION_TIMEOUT = 180  # secondes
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
    try:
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
            timeout=CONVERSION_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"LibreOffice : conversion en {fmt} de {source.name} interrompue après {CONVERSION_TIMEOUT} s"
            " (instance LibreOffice bloquée ?)"
        ) from exc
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


def example_spans(headings: list[Heading], total_pages: int | None = None) -> list[ExampleSpan]:
    """Chaque compétence (niveau 2) s'étend jusqu'à la compétence suivante, au titre de niveau 0 suivant
    ou, à défaut, jusqu'à la dernière page du document."""
    spans: list[ExampleSpan] = []
    for index, heading in enumerate(headings):
        if heading.level != 2:
            continue
        following = next((h for h in headings[index + 1 :] if h.level in (0, 2)), None)
        if following is not None:
            pages = following.page - heading.page
        elif total_pages is not None:
            pages = total_pages - heading.page + 1
        else:
            pages = 1
        spans.append(ExampleSpan(heading.title, heading.page, pages))
    return spans


def check_pagination(headings: list[Heading], total_pages: int) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if total_pages > MAX_TOTAL_PAGES:
        errors.append(f"{total_pages} pages (maximum {MAX_TOTAL_PAGES})")
    spans = example_spans(headings, total_pages)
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
