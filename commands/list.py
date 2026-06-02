"""List all monitored sites."""

import argparse
import sqlite3

from rich.console import Console
from rich.table import Table

from db.db import all as db_all
from db.models import Site

console = Console()


def configure(subparser: argparse.ArgumentParser) -> None:
    pass


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    rows = db_all(cnx, "sites", "url")
    if not rows:
        console.print("[yellow]No sites configured.[/]")
        return

    table = Table("URL", "Title", "Description")
    for r in rows:
        site = Site(*r)
        table.add_row(site.url, site.title, site.description)

    console.print(table)
