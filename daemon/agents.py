import logging
from collections.abc import Generator
from dataclasses import dataclass

import requests
from requests import Response

from db.repo import Repo, Site, Snapshot

from .html import extract_text, hash_text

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


def agent_requests(site: Site) -> Generator[tuple[str, Response]]:
    for agent, headers in HTTP_AGENTS:
        yield agent, requests.get(site.url, headers)


@dataclass
class Page:
    site: Site
    response: Response
    hash: str
    agent: str


def pages(site: Site, repo: Repo):
    for agent, response in agent_requests(site):
        error: Exception | None = None
        page = Page(
            site,
            response,
            hash=hash_text(extract_text(response.text)),
            agent=agent,
        )
        try:
            yield page
        except Exception as e:
            error = e
            log.error(e)

        repo.add_snapshot(
            Snapshot(
                site_url=site.url,
                status_code=response.status_code,
                content_hash=page.hash,
                error=str(error) if error else None,
                agent=agent,
            )
        )

        if error:
            log.error("%s [%s] — fetch failed: %s", site.url, agent, error)
            continue

        log.debug(
            "%s [%s] — HTTP %d (%s)",
            site.url,
            agent,
            response.status_code,
            (page.hash or "?")[:8],
        )
