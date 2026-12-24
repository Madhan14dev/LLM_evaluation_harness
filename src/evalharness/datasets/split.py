"""Reproducible stratified split into development and held-out sets, plus the public manifest."""

import hashlib
import math
import random
from collections import Counter, defaultdict
from datetime import UTC, datetime

from pydantic import Field

from evalharness.contracts import Case
from evalharness.contracts._base import Contract
from evalharness.contracts.case import Split

STRATUM_PREFIX = "type:"


class SplitSummary(Contract):
    count: int
    sha256: str
    by_type: dict[str, int]
    by_difficulty: dict[str, int]


class Manifest(Contract):
    """Published for every split, so held-out results can be verified without publishing the cases."""

    dataset_version: str
    created_at: datetime
    seed: int
    held_out_fraction: float = Field(gt=0, lt=1)
    splits: dict[Split, SplitSummary]


def stratum(case: Case) -> str:
    """The case's single 'type:' tag, which the split keeps in proportion."""
    types = [tag for tag in case.tags if tag.startswith(STRATUM_PREFIX)]
    if len(types) != 1:
        raise ValueError(f"{case.case_id} needs exactly one '{STRATUM_PREFIX}' tag, has {types}")
    return types[0]


def stratified_split(
    cases: tuple[Case, ...], held_out_fraction: float, seed: int
) -> tuple[tuple[Case, ...], tuple[Case, ...]]:
    """Return (development, held_out), with each case's split field set.

    Every stratum contributes its share of held-out cases; the largest-remainder
    method makes the total exactly round(len(cases) * held_out_fraction).
    """
    groups: dict[str, list[Case]] = defaultdict(list)
    for case in sorted(cases, key=lambda c: c.case_id):
        groups[stratum(case)].append(case)

    quotas = _apportion({name: len(group) for name, group in groups.items()}, held_out_fraction)
    rng = random.Random(seed)
    held_out_ids: set[str] = set()
    for name in sorted(groups):
        held_out_ids.update(case.case_id for case in rng.sample(groups[name], quotas[name]))

    development = tuple(_with_split(c, "development") for c in cases if c.case_id not in held_out_ids)
    held_out = tuple(_with_split(c, "held_out") for c in cases if c.case_id in held_out_ids)
    return development, held_out


def summarize_split(cases: tuple[Case, ...], content: bytes) -> SplitSummary:
    return SplitSummary(
        count=len(cases),
        sha256=hashlib.sha256(content).hexdigest(),
        by_type=dict(sorted(Counter(stratum(c) for c in cases).items())),
        by_difficulty=dict(sorted(Counter(c.difficulty for c in cases).items())),
    )


def build_manifest(
    dataset_version: str,
    seed: int,
    held_out_fraction: float,
    summaries: dict[Split, SplitSummary],
) -> Manifest:
    return Manifest(
        dataset_version=dataset_version,
        created_at=datetime.now(UTC),
        seed=seed,
        held_out_fraction=held_out_fraction,
        splits=summaries,
    )


def _apportion(sizes: dict[str, int], fraction: float) -> dict[str, int]:
    exact = {name: size * fraction for name, size in sizes.items()}
    quotas = {name: math.floor(value) for name, value in exact.items()}
    remaining = round(sum(sizes.values()) * fraction) - sum(quotas.values())
    by_remainder = sorted(exact, key=lambda name: (-(exact[name] - quotas[name]), name))
    for name in by_remainder[:remaining]:
        quotas[name] += 1
    return quotas


def _with_split(case: Case, split: Split) -> Case:
    return case.model_copy(update={"split": split})
