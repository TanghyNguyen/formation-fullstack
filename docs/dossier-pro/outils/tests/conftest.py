import json
from pathlib import Path

import pytest

from build_dp import ROOT

EXAMPLE = """---
activite: {activite}
exemple: {exemple}
service: Formation CDA — projet Guitar App
du: 2026-05-15
au: 2026-11-19
---
## Tâches
Je configure **Prisma** avec `pnpm` pour l'exemple {activite}-{exemple}.

- Je crée le dépôt.
- Je rédige le README.

## Moyens
Next.js et FastAPI.

## Avec qui
Seul, suivi par les formateurs du C2RT.
"""

ALL_KEYS = [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (3, 3)]


def write_examples(directory: Path, keys=ALL_KEYS) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    for activite, exemple in keys:
        (directory / f"at{activite}-{exemple}.md").write_text(
            EXAMPLE.format(activite=activite, exemple=exemple), encoding="utf-8"
        )
    return directory


@pytest.fixture
def config() -> dict:
    return json.loads((ROOT / "dp.json").read_text(encoding="utf-8"))
