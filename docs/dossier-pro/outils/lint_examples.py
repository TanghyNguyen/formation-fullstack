"""Contrôle les exemples du dossier professionnel (structure, budget de mots, « je »)."""

from __future__ import annotations

import sys
from pathlib import Path

from dp_markdown import ExampleError, lint_example, parse_example

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "exemples"


def main(argv: list[str] | None = None) -> int:
    paths = [Path(arg) for arg in (argv if argv is not None else sys.argv[1:])]
    if not paths:
        paths = sorted(EXAMPLES_DIR.glob("*.md"))
    failed = False
    for path in paths:
        try:
            problems = lint_example(parse_example(path.read_text(encoding="utf-8-sig"), path.stem))
        except ExampleError as exc:
            problems = [str(exc)]
        except (OSError, UnicodeDecodeError) as exc:
            problems = [f"{path.stem} : lecture impossible ({exc})"]
        status = "OK" if not problems else "À REVOIR"
        print(f"{path.name} : {status}")
        for problem in problems:
            print(f"  - {problem}")
        failed = failed or bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
