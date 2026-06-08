from dataclasses import dataclass


@dataclass
class Site:
    url: str
    title: str
    description: str


@dataclass
class Snapshot:
    site_url: str
    status_code: int | None
    content_hash: str | None
    content: str | None
    error: str | None
    agent: str = "live"


@dataclass
class RequestLog:
    site_url: str
    status_code: int | None
    elapsed_ms: int | None
    agent: str = "live"
    checked_at: str | None = None
