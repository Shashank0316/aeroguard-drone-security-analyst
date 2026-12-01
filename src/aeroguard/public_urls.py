"""Build absolute public URLs for files served by Streamlit Community Cloud."""

from __future__ import annotations

import os
from urllib.parse import quote, urlsplit, urlunsplit

DEFAULT_PUBLIC_APP_URL = "https://aeroguard-drone-security-analyst.streamlit.app"


def public_static_url(filename: str, base_url: str | None = None) -> str:
    """Return an absolute root-level Streamlit static URL.

    Streamlit Community Cloud can render an app inside an internal ``/~/+/``
    route. Relative markdown links are then resolved beneath that route. Using
    an absolute origin + root path avoids accidentally generating
    ``/~/+/app/static/...`` links.
    """
    name = (filename or "").strip().replace("\\", "/")
    if not name or name.startswith("/") or any(part in {"", ".", ".."} for part in name.split("/")):
        raise ValueError("filename must be a safe relative static-file path")

    configured_base = (
        base_url
        or os.getenv("AEROGUARD_PUBLIC_APP_URL")
        or DEFAULT_PUBLIC_APP_URL
    ).strip()
    parsed = urlsplit(configured_base)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise ValueError("AEROGUARD_PUBLIC_APP_URL must be an absolute HTTP(S) URL")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("AEROGUARD_PUBLIC_APP_URL must be an origin URL without credentials/query")

    origin = urlunsplit((parsed.scheme, parsed.netloc, "", "", ""))
    encoded_name = quote(name, safe="/")
    return f"{origin}/app/static/{encoded_name}"
