"""Génère le dossier professionnel (.docx) à partir du modèle officiel et des exemples Markdown."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from docx import Document

from dp_docx import (
    TemplateError,
    clear_prefilled_look,
    fill_date,
    fill_picture,
    fill_rich,
    fill_text,
    find_example_slots,
    find_illustration_slots,
    find_sdt_by_text,
    keep_with_next,
)
from dp_markdown import Example, ExampleError, parse_example

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "modele" / "dossier-professionnel-cda.docx"
OUTPUT = ROOT / "dist" / "dossier-professionnel-cda.docx"
CANDIDAT_FIELDS = {
    "nom_naissance": "Nom de naissance",
    "nom_usage": "Nom d'usage",
    "prenom": "Prénom",
    "adresse": "Adresse",
    "code_postal_ville": "Code Postal VILLE",
    "ville_signature": "Ville",
}
CANDIDAT_WARNING = "informations personnelles à compléter (candidat.local.json)"


def load_examples(directory: Path) -> dict[tuple[int, int], Example]:
    examples: dict[tuple[int, int], Example] = {}
    for path in sorted(directory.glob("*.md")):
        example = parse_example(path.read_text(encoding="utf-8"), path.stem)
        key = (example.activite, example.exemple)
        if key in examples:
            raise ExampleError(f"{path.stem} : exemple {key[0]}-{key[1]} déjà défini par {examples[key].slug}")
        examples[key] = example
    return examples


def _fill_example(slots, example: Example, organisme: str) -> None:
    clear_prefilled_look(slots.titre)
    fill_rich(slots.taches, example.sections["taches"])
    fill_rich(slots.moyens, example.sections["moyens"])
    fill_rich(slots.avec_qui, example.sections["avec_qui"])
    fill_rich(slots.complements, example.sections.get("complements", ()))
    fill_text(slots.organisme, organisme)
    fill_text(slots.service, example.service)
    fill_date(slots.dates[0], example.du)
    fill_date(slots.dates[1], example.au)


def _fill_candidat(document, candidat: dict) -> bool:
    """Remplit les informations personnelles fournies ; renvoie False s'il en manque."""
    complete = True
    for key, label in CANDIDAT_FIELDS.items():
        value = (candidat.get(key) or "").strip()
        if value:
            fill_text(find_sdt_by_text(document, label), value)
        elif key != "nom_usage":
            complete = False
    nom = (candidat.get("nom_usage") or candidat.get("nom_naissance") or "").strip()
    prenom = (candidat.get("prenom") or "").strip()
    if nom and prenom:
        fill_text(find_sdt_by_text(document, "NOM Prénom"), f"{nom.upper()} {prenom}")
    signature = (candidat.get("date_signature") or "").strip()
    if signature:
        fill_date(find_sdt_by_text(document, "date"), date.fromisoformat(signature))
    else:
        complete = False
    return complete


def build(
    template: Path,
    examples: dict[tuple[int, int], Example],
    config: dict,
    candidat: dict,
    output: Path,
    base_dir: Path,
    strict: bool = False,
) -> list[str]:
    document = Document(str(template))
    slots = find_example_slots(document)
    unknown = sorted(set(examples) - set(slots))
    if unknown:
        raise ExampleError(f"exemples hors modèle : {unknown}")

    warnings: list[str] = []
    for key in sorted(slots):
        example = examples.get(key)
        if example is None:
            message = f"exemple {key[0]}-{key[1]} non rédigé"
            if strict:
                raise ExampleError(message)
            warnings.append(message)
            continue
        _fill_example(slots[key], example, config["organisme"])

    fill_text(find_sdt_by_text(document, "Intitulé du titre professionnel"), config["titre"])
    if not _fill_candidat(document, candidat):
        warnings.append(CANDIDAT_WARNING)

    pairs = find_illustration_slots(document)
    illustrations = config.get("illustrations", [])
    if len(illustrations) > len(pairs):
        raise TemplateError(f"{len(illustrations)} illustrations pour {len(pairs)} emplacements")
    for (title_sdt, picture_sdt), item in zip(pairs, illustrations):
        fill_text(title_sdt, item["titre"])
        keep_with_next(title_sdt)
        fill_picture(document, picture_sdt, (base_dir / item["image"]).resolve())

    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output))
    return warnings


def build_from_repo(output: Path = OUTPUT, strict: bool = False) -> list[str]:
    config = json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
    candidat_path = ROOT / "candidat.local.json"
    candidat = json.loads(candidat_path.read_text(encoding="utf-8")) if candidat_path.exists() else {}
    return build(TEMPLATE, load_examples(ROOT / "exemples"), config, candidat, output, ROOT, strict=strict)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exige les 11 exemples")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    try:
        warnings = build_from_repo(args.output, strict=args.strict)
    except (ExampleError, TemplateError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"Attention : {warning}")
    print(f"Dossier généré : {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
