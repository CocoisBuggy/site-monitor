import argparse

from commands import add, check, daemon, remove
from commands import list as list_cmd


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="site-monitor",
        description="""
        Monitor a largely static content-heavy website to determine sudden deviation
        from a measured baseline. Also has a bunch of static patterns for spam that
        the tool will attempt to detect.
        """,
        epilog="Do not succumb to wordpression",
    )

    parser.add_argument("--db", default="local.db", help="Path to the SQLite database")
    parser.add_argument(
        "--cache",
        action="store_true",
        help="Cache HTTP responses in .cache/ for faster development "
        "(reuse cached responses on subsequent runs)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    for name, cmd in [
        ("add", add),
        ("remove", remove),
        ("check", check),
        ("daemon", daemon),
        ("list", list_cmd),
    ]:
        sub = subparsers.add_parser(name, help=cmd.__doc__)
        cmd.configure(sub)

    return parser
