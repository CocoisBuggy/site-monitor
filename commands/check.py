"""Run a single check against all sites (or a specified site)."""

import argparse
import sqlite3

from alive_progress import alive_bar

import daemon
from db.repo import Repo, Site


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("--site", help="Specific site URL to check")
    subparser.add_argument(
        "--no-screenshot",
        action="store_false",
        dest="screenshot",
        default=True,
        help="Skip taking screenshots",
    )


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    repo = Repo(cnx)
    sites: list[Site]

    if args.site:
        site = repo.get_site(args.site)

        if site is None:
            raise Exception(f"Cannot find a site like {args.site}, you may need to [add] it")

        sites = [site]

    else:
        sites = repo.all_sites()

    with alive_bar(len(sites)) as bar:
        for site in sites:
            bar.text(f"Checking {site.url}")
            daemon.check(site, repo, use_cache=args.cache, screenshot=args.screenshot)
            bar()
