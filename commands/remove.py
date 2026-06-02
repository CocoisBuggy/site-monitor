"""Remove a monitored site."""

import argparse
import sqlite3

from rich.console import Console
from rich.prompt import Confirm

from db.db import get
from db.models import Site
from db.repo import Repo

console = Console()


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("url", help="URL of the site to remove")
    subparser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip confirmation prompt",
    )


def _ensure_scheme(url: str) -> str:
    if "://" not in url:
        url = f"https://{url}"
    return url


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    args.url = _ensure_scheme(args.url)

    row = get(cnx, "sites", "url", args.url)
    if row is None:
        console.print(f"[red]Site not found:[/] {args.url}")
        return

    site = Site(*row)
    console.print(f"[bold]URL:[/]  {site.url}")
    console.print(f"[bold]Title:[/] {site.title}")
    console.print(f"[bold]Desc:[/]  {site.description}")

    if not args.yes and not Confirm.ask("Remove this site?"):
        console.print("[red]Aborted.[/]")
        return

    Repo(cnx).remove_site(site.url)
    console.print("[green]Site removed.[/]")
