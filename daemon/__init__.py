import logging
import sys

from .checker import check
from .orchestrator import setup
from .runner import runner

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)

__all__ = [
    "setup",
    "runner",
    "check",
]
