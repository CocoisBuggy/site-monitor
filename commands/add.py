"""
Add a site to monitor.
"""

import argparse
import sqlite3

import requests
from bs4 import BeautifulSoup
from rich.console import Console
from rich.prompt import Confirm

from daemon import cache
from db.models import Site
from db.repo import Repo

console = Console()


def configure(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument("url", help="URL of the site to add", nargs="+")
    subparser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch and display info without adding",
    )
    subparser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Skip confirmation prompt",
    )


def _extract_title(soup: BeautifulSoup) -> str:
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    return ""


def _extract_description(soup: BeautifulSoup) -> str:
    tag = soup.find("meta", attrs={"name": "description"})
    if tag and tag.get("content"):
        return tag["content"].strip()
    return ""


def _ensure_scheme(url: str) -> str:
    if "://" not in url:
        url = f"https://{url}"
    return url


def run(args: argparse.Namespace, cnx: sqlite3.Connection) -> None:
    for url in args.url:
        url = _ensure_scheme(url)

        try:
            if args.cache:
                cached = cache.load(url, "live")
                if cached is not None:
                    console.print(f"[dim]Using cached response for {url}[/]")
                    resp = cached
                else:
                    with console.status(f"Fetching [bold]{url}[/]..."):
                        resp = requests.get(url, timeout=15)
                        resp.raise_for_status()
                        cache.save(url, "live", resp.status_code, resp.text, dict(resp.headers))
            else:
                with console.status(f"Fetching [bold]{url}[/]..."):
                    resp = requests.get(url, timeout=15)
                    resp.raise_for_status()

            soup = BeautifulSoup(resp.text, "html.parser")
            title = _extract_title(soup)
            description = _extract_description(soup)

            console.print(f"[bold]URL:[/]  {url}")
            console.print(f"[bold]Title:[/] {title or '(none)'}")
            console.print(f"[bold]Desc:[/]  {description or '(none)'}")

            if args.dry_run:
                console.print("[yellow]Dry-run — not added.[/]")
                continue

            if not args.yes and not Confirm.ask("Add this site?"):
                console.print("[red]Aborted.[/]")
                return

            Repo(cnx).add_site(Site(url=url, title=title, description=description))
            console.print(f"[green]Site added. {url}[/]")
        except Exception as e:
            console.print(f"[red]failed to add {url} because {e}[/]")
