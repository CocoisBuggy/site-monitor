import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (
    url         TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS snapshots (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    site_url     TEXT NOT NULL REFERENCES sites(url),
    status_code  INTEGER,
    content_hash TEXT,
    content     TEXT,
    error        TEXT,
    agent        TEXT NOT NULL DEFAULT 'live',
    checked_at   TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS request_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    site_url    TEXT NOT NULL REFERENCES sites(url),
    status_code INTEGER,
    elapsed_ms  INTEGER,
    agent       TEXT NOT NULL DEFAULT 'live',
    checked_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def provide_schema(cnx: sqlite3.Connection):
    cnx.executescript(SCHEMA)


def insert(cnx: sqlite3.Connection, table: str, data: dict) -> None:
    cols = ", ".join(data)
    placeholders = ", ".join(["?"] * len(data))
    sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
    cnx.execute(sql, list(data.values()))


def get(cnx: sqlite3.Connection, table: str, pk: str, value: object) -> sqlite3.Row | None:
    return cnx.execute(f"SELECT * FROM {table} WHERE {pk} = ?", (value,)).fetchone()


def all(cnx: sqlite3.Connection, table: str, order: str = "rowid") -> list[sqlite3.Row]:
    return cnx.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()


def delete(cnx: sqlite3.Connection, table: str, pk: str, value: object) -> None:
    cnx.execute(f"DELETE FROM {table} WHERE {pk} = ?", (value,))
