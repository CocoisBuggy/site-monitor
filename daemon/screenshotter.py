import logging
from pathlib import Path
from urllib.parse import urlparse

log = logging.getLogger(__name__)

_browser = None


def get_browser():
    global _browser
    if _browser is None:
        try:
            from playwright.sync_api import sync_playwright

            p = sync_playwright().start()
            _browser = p.chromium.launch(headless=True)
        except Exception:
            log.warning("Playwright browser unavailable — screenshots disabled", exc_info=True)
            return None
    return _browser


def close_browser():
    global _browser
    if _browser is not None:
        try:
            _browser.close()
        except Exception:
            pass
        _browser = None


def capture_screenshot(html: str, site_url: str, agent: str) -> bool:
    browser = get_browser()
    if browser is None:
        return False

    hostname = urlparse(site_url).hostname or "unknown"
    out = Path("screenshots") / f"{hostname}-{agent}.png"
    out.parent.mkdir(parents=True, exist_ok=True)

    try:
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent=(
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()
        page.set_content(html, wait_until="domcontentloaded")
        page.wait_for_timeout(1000)
        page.screenshot(path=str(out), full_page=True)
        page.close()
        context.close()
        log.debug("Screenshot saved: %s", out)
        return True
    except Exception:
        log.warning("Failed to capture screenshot for %s [%s]", site_url, agent, exc_info=True)
        return False
