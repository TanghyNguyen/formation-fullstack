"""Génère le dossier complet (.docx, .pdf, .odt) avec sommaire à jour et contrôles de pagination."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document

from build_dp import OUTPUT, build_from_repo
from dp_markdown import ExampleError
from dp_pdf import (
    Heading,
    check_pagination,
    convert,
    example_spans,
    page_count,
    read_outline,
    render_pages,
    toc_pages,
    update_toc,
)


def _convert_with_toc(output: Path) -> tuple[Path, Path, list[Heading]]:
    """Passe 1 : PDF provisoire pour lire les pages ; passe 2 : PDF et ODT avec le sommaire à jour."""
    with tempfile.TemporaryDirectory() as tmp:
        draft = convert(output, "pdf", Path(tmp))
        headings = read_outline(draft)
    document = Document(str(output))
    update_toc(document, headings)
    document.save(str(output))

    pdf = convert(output, "pdf", output.parent)
    odt = convert(output, "odt", output.parent)
    return pdf, odt, read_outline(pdf)


def finalize(strict: bool = False, pages: bool = False) -> int:
    try:
        warnings = build_from_repo(OUTPUT, strict=strict)
        pdf, odt, headings = _convert_with_toc(OUTPUT)
    except (ExampleError, RuntimeError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        print(f"Erreur : LibreOffice a échoué ({exc.returncode}) : {exc.stderr!r}", file=sys.stderr)
        return 1

    total = page_count(pdf)
    errors, pagination_warnings = check_pagination(headings, total)
    if toc_pages(Document(str(OUTPUT))) != [str(h.page) for h in headings]:
        errors.append("sommaire décalé après la mise à jour : relancer la génération")

    print(f"{total} pages — {OUTPUT.name}, {pdf.name}, {odt.name} dans {OUTPUT.parent}")
    for span in example_spans(headings, total):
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
