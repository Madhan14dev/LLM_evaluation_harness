"""Loads the knowledge base the app answers from."""

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CORPUS_PATH = Path(__file__).parent / "data" / "passages.jsonl"


@dataclass(frozen=True)
class Passage:
    passage_id: str
    title: str
    text: str

    @property
    def searchable_text(self) -> str:
        return f"{self.title}. {self.text}"


def load_passages(path: Path = DEFAULT_CORPUS_PATH) -> tuple[Passage, ...]:
    passages: list[Passage] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                passages.append(Passage(record["passage_id"], record["title"], record["text"]))

    ids = [passage.passage_id for passage in passages]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate passage IDs in {path}")
    return tuple(passages)
