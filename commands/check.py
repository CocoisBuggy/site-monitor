"""Run a single check against all sites (or a specified site)."""

import argparse
import sqlite3

import daemon
from db.repo import Repo, Site


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("--site", help="Specific site URL to check")


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    repo = Repo(cnx)
    sites: list[Site]

    if args.site:
        site = repo.get_site(args.site)

        if site is None:
            raise Exception(
                f"Cannot find a site like {args.site}, you may need to [add] it"
            )

        sites = [site]

    else:
        sites = repo.all_sites()

    for site in sites:
        print(f"Checking {site.url}...")
        if daemon.check(site, repo):
            print("No spam detected!")
        else:
            print("Spam detected :(")
