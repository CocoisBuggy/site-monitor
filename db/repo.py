from dataclasses import asdict
from sqlite3 import Connection

from db import db
from db.models import Site, Snapshot


class Repo:
    __conn: Connection

    def __init__(self, cnx: Connection) -> None:
        self._conn = cnx

    def add_site(self, site: Site) -> None:
        db.insert(self._conn, "sites", asdict(site))
        self._conn.commit()

    def remove_site(self, url: str) -> None:
        db.delete(self._conn, "snapshots", "site_url", url)
        db.delete(self._conn, "sites", "url", url)
        self._conn.commit()

    def get_site(self, url: str) -> Site | None:
        row = db.get(self._conn, "sites", "url", url)
        if row is None:
            return None
        return Site(*row)

    def all_sites(self) -> list[Site]:
        return [Site(*r) for r in db.all(self._conn, "sites", "url")]

    def add_snapshot(self, snap: Snapshot) -> None:
        last = self._conn.execute(
            """
            SELECT content_hash FROM snapshots
            WHERE site_url = ? AND agent = ?
            ORDER BY checked_at DESC LIMIT 1
            """,
            (snap.site_url, snap.agent),
        ).fetchone()

        if last is not None and last[0] == snap.content_hash:
            return

        db.insert(self._conn, "snapshots", asdict(snap))

        self._conn.execute(
            """
            DELETE FROM snapshots WHERE id NOT IN (
                SELECT id FROM (
                    SELECT id FROM snapshots
                    WHERE site_url = ? AND agent = ?
                    ORDER BY checked_at DESC LIMIT 100
                )
            ) AND site_url = ? AND agent = ?
            """,
            (snap.site_url, snap.agent, snap.site_url, snap.agent),
        )

        self._conn.commit()

    def get_snapshots(
        self, site_url: str, limit: int = 10, agent: str | None = None
    ) -> list[Snapshot]:
        if agent:
            rows = self._conn.execute(
                """
                SELECT site_url, status_code, content_hash, content, error, agent
                FROM snapshots WHERE site_url = ? AND agent = ?
                ORDER BY checked_at DESC LIMIT ?
                """,
                (site_url, agent, limit),
            ).fetchall()
        else:
            rows = self._conn.execute(
                """
                SELECT site_url, status_code, content_hash, content, error, agent
                FROM snapshots WHERE site_url = ?
                ORDER BY checked_at DESC LIMIT ?
                """,
                (site_url, limit),
            ).fetchall()
        return [Snapshot(*r) for r in rows]

    def add_request_log(
        self, site_url: str, status_code: int | None, elapsed_ms: int | None, agent: str = "live"
    ) -> None:
        db.insert(
            self._conn,
            "request_log",
            {
                "site_url": site_url,
                "status_code": status_code,
                "elapsed_ms": elapsed_ms,
                "agent": agent,
            },
        )
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "Repo":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
