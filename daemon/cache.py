import hashlib
import json
import logging
import os
from pathlib import Path

CACHE_DIR = Path(".cache")
log = logging.getLogger(__name__)


class CachedResponse:
    def __init__(self, status_code: int, text: str, headers: dict | None = None):
        self.status_code = status_code
        self.text = text
        self.headers = headers or {}
        self.ok = 200 <= status_code < 400


def _key(url: str, agent: str) -> str:
    return hashlib.sha256(f"{url}::{agent}".encode()).hexdigest()


def _path(url: str, agent: str) -> Path:
    return CACHE_DIR / _key(url, agent)


def load(url: str, agent: str) -> CachedResponse | None:
    path = _path(url, agent)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        return CachedResponse(data["status_code"], data["text"], data.get("headers"))
    except (json.JSONDecodeError, KeyError, OSError) as e:
        log.warning("Failed to read cache for %s [%s]: %s", url, agent, e)
        return None


def save(
    url: str,
    agent: str,
    status_code: int,
    text: str,
    headers: dict | None = None,
) -> None:
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = _path(url, agent)
    data = {"status_code": status_code, "text": text, "headers": headers or {}}
    path.write_text(json.dumps(data, indent=2))
