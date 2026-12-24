"""Reading and writing JSON Lines dataset files."""

from collections import Counter
from pathlib import Path

from evalharness.contracts import Case


def load_cases(path: Path) -> tuple[Case, ...]:
    """Read a dataset file. One file must hold one dataset version and unique case IDs."""
    with path.open(encoding="utf-8") as handle:
        cases = tuple(Case.model_validate_json(line) for line in handle if line.strip())

    if not cases:
        raise ValueError(f"{path} contains no cases")
    duplicates = sorted(case_id for case_id, count in Counter(c.case_id for c in cases).items() if count > 1)
    if duplicates:
        raise ValueError(f"{path} has duplicate case IDs: {duplicates}")
    versions = {case.dataset_version for case in cases}
    if len(versions) > 1:
        raise ValueError(f"{path} mixes dataset versions: {sorted(versions)}")
    return cases


def write_cases(cases: tuple[Case, ...], path: Path) -> bytes:
    """Write cases one per line with LF endings, and return the exact bytes written (for hashing)."""
    content = "".join(case.model_dump_json() + "\n" for case in cases).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return content
