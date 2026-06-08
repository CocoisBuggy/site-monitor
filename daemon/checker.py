import logging

import requests

from db.repo import Repo, Site

from .agents import Page, pages
from .spam import check_spam

log = logging.getLogger(__name__)


def site_changed(site_url: str, repo: Repo, page: Page) -> bool:
    snaps = repo.get_snapshots(site_url, limit=2, agent=page.agent)

    if len(snaps) < 2:
        return False

    prev = snaps[1]
    return prev.status_code != page.response.status_code or prev.content_hash != page.hash


def check(
    site: Site,
    repo: Repo,
    use_cache: bool = False,
    screenshot: bool = True,
) -> bool:
    log.debug("Checking: %s", site.url)

    any_change = False

    try:
        for page in pages(site, repo, use_cache=use_cache, screenshot=screenshot):
            code = page.response.status_code

            if code and code >= 500:
                log.warning("%s [%s] — HTTP %d", site.url, page.agent, code)
                any_change = True

            if not site_changed(site.url, repo, page):
                continue

            log.info("%s [%s] — CHANGE DETECTED", site.url, page.agent)
            any_change = True

            if page.response.text:
                spam_result = check_spam(page.response.text, url=site.url)

                if spam_result.is_spam:
                    log.warning(
                        "%s [%s] — spam detected: %s",
                        site.url,
                        page.agent,
                        spam_result.reasons,
                    )

            history = getattr(page.response, "history", None)

            if history:
                final_url = getattr(page.response, "url", site.url)
                chain = " -> ".join(r.url for r in history) + " -> " + final_url
                log.warning(
                    "%s [%s] — redirect: %s",
                    site.url,
                    page.agent,
                    chain,
                )
    except requests.RequestException as e:
        log.warning("%s — connection error: %s", site.url, e)
        any_change = True

    if any_change:
        log.warning("%s — PROBLEM DETECTED", site.url)

    return not any_change
