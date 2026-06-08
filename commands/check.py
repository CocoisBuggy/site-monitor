"""Run a single check against all sites (or a specified site)."""

import argparse
import sqlite3
from collections.abc import Sequence

from alive_progress import alive_bar
from rich.console import Console
from rich.table import Table

import daemon
from db.repo import Repo, Site

console = Console()


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("--site", help="Specific site URL to check")
    subparser.add_argument(
        "--no-screenshot",
        action="store_false",
        dest="screenshot",
        default=True,
        help="Skip taking screenshots",
    )


def _report(results: Sequence[tuple[str, bool, int | None, str | None]]) -> None:
    passed = sum(1 for _, ok, _, _ in results if ok)
    failed = len(results) - passed

    table = Table("Status", "URL", "Code", "Error")
    for url, ok, code, error in results:
        status = "[green]PASS[/]" if ok else "[red]FAIL[/]"
        code_str = str(code) if code is not None else ""
        error_str = error or ""
        table.add_row(status, url, code_str, error_str)

    console.print()
    console.print(table)
    console.print(f"[green]{passed} passed[/], [red]{failed} failed[/]")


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

    results: list[tuple[str, bool, int | None, str | None]] = []

    with alive_bar(len(sites)) as bar:
        for site in sites:
            bar.text(f"Checking {site.url}")
            ok = daemon.check(site, repo, use_cache=args.cache, screenshot=args.screenshot)
            snaps = repo.get_snapshots(site.url, limit=1)
            code = snaps[0].status_code if snaps else None
            error = snaps[0].error if snaps else None
            results.append((site.url, ok, code, error))
            bar()

    _report(results)
