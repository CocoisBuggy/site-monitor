import logging
from threading import Event

from db.models import Site
from db.repo import Repo

from .checker import check
from .config import Config


def runner(site: Site, repo: Repo, stopped: Event, config: Config):
    log = logging.getLogger(f"{__name__}.{site.url.split('://')[-1]}")
    log.info("Monitoring...")

    while not stopped.is_set():
        log.debug("tick")

        if stopped.wait(timeout=config.interval):
            continue

        try:
            if check(site, repo, use_cache=config.use_cache, screenshot=config.screenshot):
                log.debug("- OK")
                continue

            log.warning("CHANGE DETECTED")
        except Exception as e:
            log.exception(e)

    log.info("Stopped monitoring")
