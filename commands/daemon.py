"""
Run the monitoring daemon.

This is a continuous process that runs in the background pinging and monitoring
the sites that the user has specified. The user may alter the sites as they choose
while the daemon is running without crashing the daemon.
"""

import argparse
import logging
import sqlite3
import sys

import daemon
from daemon.config import Config


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument(
        "--interval",
        type=int,
        default=300,
        help="""
        The interval specifies the shortest possible window between checks for a given site.
        the actual interval may be influenced by any number of things, but this is intended
        as the shortest possible timer.
        """,
    )
    subparser.add_argument(
        "--no-screenshot",
        action="store_false",
        dest="screenshot",
        default=True,
        help="Skip taking screenshots",
    )


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )

    daemon.setup(
        cnx, Config(interval=args.interval, use_cache=args.cache, screenshot=args.screenshot)
    )
