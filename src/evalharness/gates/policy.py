"""Reads gate policies and baselines from disk."""

from pathlib import Path

import yaml

from evalharness.contracts import Baseline, GatePolicy


def load_policy(path: Path) -> GatePolicy:
    with path.open(encoding="utf-8") as handle:
        return GatePolicy.model_validate(yaml.safe_load(handle))


def load_baseline(path: Path) -> Baseline | None:
    """Return the approved baseline, or None if none has been recorded yet."""
    if not path.is_file():
        return None
    return Baseline.model_validate_json(path.read_text(encoding="utf-8"))


def save_baseline(baseline: Baseline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(baseline.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
