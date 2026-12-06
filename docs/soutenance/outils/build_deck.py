"""Génère le diaporama : .pptx, puis .odp et .pdf, et les PNG de contrôle."""

from __future__ import annotations

import shutil
import subprocess
import zipfile
from pathlib import Path

from contenu import SLIDES
from deck import build_pptx

SOFFICE_CANDIDATES = ("soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice")
# Profil dédié : la conversion fonctionne même si LibreOffice est déjà ouvert.
LIBREOFFICE_PROFILE = "file:///tmp/lo-soutenance"
CONVERSION_TIMEOUT = 180
NOTES_MARKER = "Bonjour. Je suis candidat"
RENDER_SCALE = 2.0


def _repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / ".git").exists():
            return parent
    raise FileNotFoundError("racine du dépôt introuvable")


def find_soffice() -> str:
    for candidate in SOFFICE_CANDIDATES:
        found = shutil.which(candidate)
        if found:
            return found
        if Path(candidate).is_file():
            return candidate
    raise RuntimeError("LibreOffice (soffice) introuvable")


def convert(source: Path, fmt: str, outdir: Path) -> Path:
    """Convertit `source` en `fmt` via LibreOffice. Délai de 180 secondes."""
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


def render_slides(pdf: Path, outdir: Path, scale: float = RENDER_SCALE) -> list[Path]:
    """Rend chaque page du PDF en docs/soutenance/dist/slides/slide-XX.png."""
    import pypdfium2 as pdfium

    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("slide-*.png"):
        old.unlink()
    document = pdfium.PdfDocument(str(pdf))
    try:
        paths: list[Path] = []
        for index in range(len(document)):
            path = outdir / f"slide-{index + 1:02d}.png"
            document[index].render(scale=scale).to_pil().save(path)
            paths.append(path)
        return paths
    finally:
        document.close()


def notes_present(odp: Path) -> bool:
    """L'odp est une archive dont content.xml reprend le début de la note 1."""
    if not zipfile.is_zipfile(odp):
        return False
    with zipfile.ZipFile(odp) as archive:
        content = archive.read("content.xml").decode("utf-8")
    return NOTES_MARKER in content


def main() -> Path:
    """Écrit le pptx, l'odp, le pdf et les PNG. Le nom vient du JSON local s'il existe."""
    root = _repo_root()
    candidat_path = root / "docs" / "dossier-pro" / "candidat.local.json"
    dest = root / "docs" / "soutenance" / "dist" / "soutenance-cda.pptx"
    pptx = build_pptx(SLIDES, dest, candidat_path if candidat_path.is_file() else None)
    outdir = pptx.parent
    odp = convert(pptx, "odp", outdir)
    pdf = convert(pptx, "pdf", outdir)
    if not notes_present(odp):
        raise RuntimeError(f"{odp.name} : content.xml ne contient pas « {NOTES_MARKER} »")
    render_slides(pdf, outdir / "slides")
    return pptx


if __name__ == "__main__":
    print(main())
