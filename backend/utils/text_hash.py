import hashlib


def sha256_text(value: str) -> str:
    """Return the SHA-256 hex digest for a string."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
