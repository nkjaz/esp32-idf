import hashlib
from pathlib import Path


def normalize_path(path: str, use_forward_slash: bool = True) -> str:
    """Normalize path separators."""
    p = str(Path(path).resolve())
    if use_forward_slash:
        return p.replace("\\", "/")
    return p


def generate_idf_id(framework_path: str) -> str:
    """Generate unique ESP-IDF ID based on framework path MD5."""
    normalized = normalize_path(framework_path).lower()
    md5_hash = hashlib.md5(normalized.encode()).hexdigest()
    return f"esp-idf-{md5_hash}"
