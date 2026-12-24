"""Human review log: one verdict per case. Only approved cases enter a released dataset."""

from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import model_validator

from evalharness.contracts import Case
from evalharness.contracts._base import Contract

Verdict = Literal["pending", "approved", "rejected"]


class ReviewEntry(Contract):
    case_id: str
    verdict: Verdict
    reviewer: str | None = None
    reviewed_on: date | None = None
    note: str = ""
    """Keep notes free of question text: the log is public, and held-out cases must not leak."""

    @model_validator(mode="after")
    def _decided_entries_are_signed(self) -> "ReviewEntry":
        if self.verdict != "pending" and (not self.reviewer or self.reviewed_on is None):
            raise ValueError(f"{self.case_id}: an approved or rejected case needs a reviewer and a date")
        return self


def load_review(path: Path) -> dict[str, ReviewEntry]:
    entries: dict[str, ReviewEntry] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                entry = ReviewEntry.model_validate_json(line)
                if entry.case_id in entries:
                    raise ValueError(f"{path} has more than one entry for {entry.case_id}")
                entries[entry.case_id] = entry
    return entries


def approved_cases(cases: tuple[Case, ...], review: dict[str, ReviewEntry]) -> tuple[Case, ...]:
    """Return the approved cases. Every case must be reviewed, and the log must hold no unknown IDs."""
    case_ids = {case.case_id for case in cases}
    unknown = sorted(set(review) - case_ids)
    if unknown:
        raise ValueError(f"Review log has entries for cases that do not exist: {unknown}")
    unreviewed = sorted(
        case_id for case_id in case_ids if case_id not in review or review[case_id].verdict == "pending"
    )
    if unreviewed:
        raise ValueError(f"{len(unreviewed)} cases are still unreviewed: {unreviewed}")
    return tuple(case for case in cases if review[case.case_id].verdict == "approved")
