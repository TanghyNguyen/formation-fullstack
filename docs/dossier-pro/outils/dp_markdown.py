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
