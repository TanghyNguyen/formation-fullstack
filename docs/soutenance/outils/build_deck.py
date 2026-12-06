"""Génère le diaporama de soutenance (.pptx). Pas de conversion LibreOffice."""

from __future__ import annotations

from pathlib import Path

from contenu import SLIDES
from deck import build_pptx


def _repo_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / ".git").exists():
            return parent
    raise FileNotFoundError("racine du dépôt introuvable")


def main() -> Path:
    """Écrit docs/soutenance/dist/soutenance-cda.pptx. Le nom vient du JSON local s'il existe."""
    root = _repo_root()
    candidat_path = root / "docs" / "dossier-pro" / "candidat.local.json"
    dest = root / "docs" / "soutenance" / "dist" / "soutenance-cda.pptx"
    return build_pptx(SLIDES, dest, candidat_path if candidat_path.is_file() else None)


if __name__ == "__main__":
    print(main())
