import hashlib
import logging

import requests
from bs4 import BeautifulSoup

from db.models import Snapshot
from db.repo import Repo, Site

log = logging.getLogger(__name__)

HTTP_AGENTS: list[tuple[str, dict[str, str]]] = [
    ("live", {}),
    (
        "googlebot",
        {
            "User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
        },
    ),
    (
        "bingbot",
        {
            "User-Agent": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"
        },
    ),
]


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    container = soup.find("main") or soup.find("article") or soup.find("body")
    if container is None:
        return soup.get_text(separator=" ", strip=True)
    return container.get_text(separator=" ", strip=True)


def _hash_text(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()


def _fetch_http(
    url: str, headers: dict | None = None
) -> tuple[int | None, str | None, str | None]:
    try:
        resp = requests.get(url, timeout=15, headers=headers or {})
        body = extract_text(resp.text)
        return resp.status_code, _hash_text(body), None
    except requests.RequestException as e:
        return None, None, str(e)


def _changed(
    site_url: str,
    repo: Repo,
    agent: str,
    status_code: int | None,
    content_hash: str | None,
) -> bool:
    snaps = repo.get_snapshots(site_url, limit=2, agent=agent)
    if len(snaps) < 2:
        return False
    prev = snaps[1]
    return prev.status_code != status_code or prev.content_hash != content_hash


def check(site: Site, repo: Repo) -> bool:
    log.debug("Checking: %s", site.url)

    agents: list[tuple[str, tuple[int | None, str | None, str | None]]] = []

    for name, headers in HTTP_AGENTS:
        result = _fetch_http(site.url, headers)
        agents.append((name, result))

    any_change = False
    for name, (status_code, content_hash, error) in agents:
        repo.add_snapshot(
            Snapshot(
                site_url=site.url,
                status_code=status_code,
                content_hash=content_hash,
                error=error,
                agent=name,
            )
        )

        if error:
            log.error("%s [%s] — fetch failed: %s", site.url, name, error)
            continue

        log.debug(
            "%s [%s] — HTTP %d (%s)",
            site.url,
            name,
            status_code,
            (content_hash or "?")[:8],
        )

        if _changed(site.url, repo, name, status_code, content_hash):
            log.info("%s [%s] — CHANGE DETECTED", site.url, name)
            any_change = True

    if any_change:
        log.warning("%s — change detected by one or more agents", site.url)

    return not any_change
