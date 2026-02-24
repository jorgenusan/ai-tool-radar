from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

TRACKING_QUERY_PARAMS = {"fbclid", "gclid", "ref"}


def normalize_identifier(value: str | None) -> str | None:
    """Normalize external identifiers (DOI, arXiv ID) for stable storage and dedup."""
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


def canonicalize_url(url: str) -> tuple[str, str]:
    """Normalize a URL and return canonical URL plus domain.

    Args:
        url: Input URL.

    Returns:
        Tuple of (canonical_url, normalized_domain).
    """
    parsed = urlparse(url.strip())
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc.lower()
    if not netloc and parsed.path:
        parsed = urlparse(f"{scheme}://{parsed.path}")
        netloc = parsed.netloc.lower()
    domain = netloc.removeprefix("www.")
    filtered_query = []
    for key, value in parse_qsl(parsed.query, keep_blank_values=True):
        if key.lower().startswith("utm_") or key.lower() in TRACKING_QUERY_PARAMS:
            continue
        filtered_query.append((key, value))
    path = parsed.path or "/"
    if path != "/":
        path = path.rstrip("/")
    canonical = urlunparse((scheme, domain, path, "", urlencode(filtered_query), ""))
    return canonical, domain
