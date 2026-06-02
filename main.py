import importlib
import sqlite3

from args import build_parser
from db.db import provide_schema


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    with sqlite3.connect(args.db, check_same_thread=False) as cnx:
        provide_schema(cnx)
        cnx.execute("PRAGMA journal_mode=WAL")

        mod = importlib.import_module(f"commands.{args.command}")
        mod.run(args, cnx)


if __name__ == "__main__":
    main()
