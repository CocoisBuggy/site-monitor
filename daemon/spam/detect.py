import logging
from dataclasses import dataclass, field

from .strategies import ALL_STRATEGIES

log = logging.getLogger(__name__)


@dataclass
class SpamResult:
    is_spam: bool = False
    score: float = 0.0
    reasons: list[str] = field(default_factory=list)


def check_spam(text: str, url: str = "") -> SpamResult:
    result = SpamResult()
    hits = 0

    for strategy in ALL_STRATEGIES:
        try:
            if strategy(text, url):
                hits += 1
                result.reasons.append(strategy.__doc__ or strategy.__name__)
        except Exception:
            log.exception("Spam strategy %s failed", strategy.__name__)

    if hits:
        result.score = hits / len(ALL_STRATEGIES)
        result.is_spam = result.score >= 0.33

    if result.is_spam:
        log.warning(
            "%s — spam detected (%.0f%%): %s", url, result.score * 100, result.reasons
        )

    return result
