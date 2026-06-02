import logging
from sqlite3 import Connection
from threading import Event, Thread

from db.repo import Repo

from .config import Config
from .runner import runner

log = logging.getLogger(__name__)


def setup(cnx: Connection, config: Config):
    stopped = Event()

    workers = []
    repo = Repo(cnx)

    sites = repo.all_sites()
    log.info(
        "Starting daemon — %d site(s) to monitor (interval=%ds)",
        len(sites),
        config.interval,
    )

    for site in sites:
        worker = Thread(
            name=f"worker-{site.url}",
            target=runner,
            args=(
                site,
                repo,
                stopped,
                config,
            ),
        )

        worker.start()
        workers.append(worker)
        log.info("Started worker for %s", site.url)

    try:
        for worker in workers:
            worker.join()
    except KeyboardInterrupt:
        log.info("Shutdown requested — stopping workers...")
        stopped.set()
        for worker in workers:
            worker.join()
        log.info("All workers stopped")
    except Exception:
        log.exception("Unexpected error in daemon")
        stopped.set()
        raise
