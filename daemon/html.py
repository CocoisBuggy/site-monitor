import hashlib
import logging

from bs4 import BeautifulSoup

log = logging.getLogger(__name__)


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    container = soup.find("main") or soup.find("article") or soup.find("body")
    if container is None:
        return soup.get_text(separator=" ", strip=True)
    return container.get_text(separator=" ", strip=True)


def hash_text(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()
