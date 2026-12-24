"""Facts recorded with every run so a result can be traced to the exact code that produced it."""

import hashlib
from pathlib import Path

LOCK_FILE = Path("uv.lock")


def lock_hash(lock_file: Path = LOCK_FILE) -> str:
    """SHA-256 of the dependency lock file. Fails loudly if it is missing, since runs must be traceable."""
    if not lock_file.is_file():
        raise FileNotFoundError(f"{lock_file} not found; run the harness from the repository root after 'uv lock'.")
    return hashlib.sha256(lock_file.read_bytes()).hexdigest()
