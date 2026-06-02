import logging
from threading import Event

from db.models import Site
from db.repo import Repo

from .checker import check
from .config import Config

log = logging.getLogger(__name__)


def runner(site: Site, repo: Repo, stopped: Event, config: Config):
    log.info("Monitoring %s", site.url)

    while not stopped.is_set():
        stopped.wait(config.interval)

        try:
            if check(site, repo):
                log.debug("%s — OK", site.url)
                continue

            log.warning("%s — CHANGE DETECTED", site.url)
        except Exception as e:
            log.exception(e)

    log.info("Stopped monitoring %s", site.url)
