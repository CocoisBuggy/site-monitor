import logging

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


def check(site: Site, repo: Repo, use_cache: bool = False, screenshot: bool = True) -> bool:
    log.debug("Checking: %s", site.url)

    any_change = False
    for page in pages(site, repo, use_cache=use_cache, screenshot=screenshot):
        if page.response.text:
            spam_result = check_spam(page.response.text, url=site.url)

            if spam_result.is_spam:
                log.warning(
                    "%s [%s] — spam detected: %s",
                    site.url,
                    page.agent,
                    spam_result.reasons,
                )

        if site_changed(site.url, repo, page):
            log.info("%s [%s] — CHANGE DETECTED", site.url, page.agent)
            any_change = True

    if any_change:
        log.warning("%s — change detected under one or more user agents", site.url)

    return not any_change
