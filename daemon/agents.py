import logging
from collections.abc import Generator
from dataclasses import dataclass

import requests
from requests import Response

from db.repo import Repo, Site, Snapshot

from . import cache
from .html import extract_text, hash_text
from .screenshotter import capture_screenshot

log = logging.getLogger(__name__)

HTTP_AGENTS: list[tuple[str, dict[str, str]]] = [
    ("live", {}),
    (
        "googlebot",
        {"User-Agent": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"},
    ),
    (
        "bingbot",
        {"User-Agent": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"},
    ),
]


def agent_requests(
    site: Site, use_cache: bool = False
) -> Generator[tuple[str, Response | cache.CachedResponse]]:
    for agent, headers in HTTP_AGENTS:
        if use_cache:
            cached = cache.load(site.url, agent)

            if cached is not None:
                log.debug("Cache hit for %s [%s]", site.url, agent)
                yield agent, cached
                continue

        log.debug(f"request to {site.url}")
        resp = requests.get(site.url, headers)

        if use_cache:
            cache.save(site.url, agent, resp.status_code, resp.text, dict(resp.headers))

        yield agent, resp


@dataclass
class Page:
    site: Site
    response: Response | cache.CachedResponse
    hash: str
    text: str
    agent: str


def pages(site: Site, repo: Repo, use_cache: bool = False, screenshot: bool = True):
    for agent, response in agent_requests(site, use_cache=use_cache):
        error: Exception | None = None
        extracted = extract_text(response.text)
        page = Page(
            site,
            response,
            hash=hash_text(extracted),
            text=extracted,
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
                content=response.text,
                error=str(error) if error else None,
                agent=agent,
            )
        )

        if screenshot:
            capture_screenshot(response.text, site.url, agent)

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
