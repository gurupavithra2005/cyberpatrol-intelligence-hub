from pathlib import Path

from app.config.settings import EVIDENCE_DIR


def is_within_directory(root: Path, candidate: Path) -> bool:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    return resolved_candidate != resolved_root and resolved_candidate.is_relative_to(resolved_root)


def resolve_evidence_file(relative_path: str) -> Path:
    root = EVIDENCE_DIR.resolve()
    candidate = (root / relative_path).resolve()
    if not is_within_directory(root, candidate) or not candidate.is_file():
        raise FileNotFoundError("Evidence file not found")
    return candidate
