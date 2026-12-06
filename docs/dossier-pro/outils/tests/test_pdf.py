import json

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


def test_last_example_without_following_section_spans_to_the_end_of_the_document():
    headings = [Heading(0, "Exemples", 4), Heading(1, "Activité", 4), Heading(2, "Compétence", 4)]

    assert example_spans(headings, total_pages=6) == [ExampleSpan("Compétence", 4, 3)]

    errors, _ = check_pagination(headings, total_pages=8)
    assert "Compétence : 5 pages (maximum 3)" in errors


def test_convert_reports_libreoffice_timeout(tmp_path, monkeypatch):
    import subprocess

    import dp_pdf

    def hanging_run(command, **kwargs):
        assert kwargs["timeout"] == dp_pdf.CONVERSION_TIMEOUT
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(dp_pdf, "find_soffice", lambda: "soffice")
    monkeypatch.setattr(dp_pdf.subprocess, "run", hanging_run)

    with pytest.raises(RuntimeError, match="LibreOffice"):
        convert(tmp_path / "dp.docx", "pdf", tmp_path)


def test_finalize_reports_libreoffice_timeout(tmp_path, monkeypatch, capsys):
    import subprocess

    import dp_pdf
    import finalize_dp

    config = json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
    examples = load_examples(write_examples(tmp_path / "exemples"))

    def fake_build(target, strict=False):
        return build(TEMPLATE, examples, config, {}, target, ROOT, strict=strict)

    def hanging_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(finalize_dp, "OUTPUT", tmp_path / "dist" / "dossier.docx")
    monkeypatch.setattr(finalize_dp, "build_from_repo", fake_build)
    monkeypatch.setattr(dp_pdf, "find_soffice", lambda: "soffice")
    monkeypatch.setattr(dp_pdf.subprocess, "run", hanging_run)

    assert finalize_dp.finalize() == 1
    assert "Erreur : LibreOffice" in capsys.readouterr().err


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


@pytest.mark.soffice
@pytest.mark.skipif(not _has_soffice(), reason="LibreOffice absent")
def test_finalize_produces_docx_pdf_odt_with_consistent_toc(tmp_path, monkeypatch, capsys):
    import finalize_dp

    config = json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
    examples = load_examples(write_examples(tmp_path / "exemples"))
    output = tmp_path / "dist" / "dossier.docx"

    def fake_build(target, strict=False):
        return build(TEMPLATE, examples, config, {}, target, ROOT, strict=strict)

    monkeypatch.setattr(finalize_dp, "OUTPUT", output)
    monkeypatch.setattr(finalize_dp, "build_from_repo", fake_build)

    assert finalize_dp.finalize() == 0

    assert output.with_suffix(".pdf").is_file()
    assert output.with_suffix(".odt").is_file()
    headings = read_outline(output.with_suffix(".pdf"))
    assert toc_pages(Document(str(output))) == [str(h.page) for h in headings]
    assert "Erreur" not in capsys.readouterr().err


def test_finalize_reports_build_errors(monkeypatch, capsys):
    import finalize_dp
    from dp_markdown import ExampleError

    def failing_build(target, strict=False):
        raise ExampleError("exemple 1-1 non rédigé")

    monkeypatch.setattr(finalize_dp, "build_from_repo", failing_build)

    assert finalize_dp.finalize(strict=True) == 1
    assert "exemple 1-1 non rédigé" in capsys.readouterr().err
