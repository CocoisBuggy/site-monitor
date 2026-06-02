import re
from collections import Counter

REPEATED_WORDS = re.compile(r"\b(\w{3,})\b.*\b\1\b.*\b\1\b", re.IGNORECASE)
ALL_CAPS_LINE = re.compile(r"^[A-Z\s]{20,}$", re.MULTILINE)


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def excessive_link_density(text: str, url: str = "") -> bool:
    """Excessive link density suggests low-quality content."""
    links = re.findall(r"https?://[^\s)]+", text)
    if not links:
        return False
    return len(links) / max(len(_words(text)), 1) > 0.3


def keyword_stuffing(text: str, url: str = "") -> bool:
    """Repeated words suggest keyword stuffing."""
    words = _words(text)
    if len(words) < 50:
        return False
    common = Counter(words).most_common(3)
    for word, count in common:
        if count > len(words) * 0.15:
            return True
    return False


def all_caps_sections(text: str, url: str = "") -> bool:
    """Large all-caps blocks are typical of spam."""
    matches = ALL_CAPS_LINE.findall(text)
    total_all_caps = sum(len(m) for m in matches)
    return total_all_caps > max(len(text) * 0.3, 100)


def gibberish_detection(text: str, url: str = "") -> bool:
    """Unusually high consonant-to-vowel ratio may indicate gibberish."""
    words = _words(text)
    if len(words) < 20:
        return False
    vowels = sum(1 for c in text.lower() if c in "aeiou")
    consonants = sum(1 for c in text.lower() if c.isalpha() and c not in "aeiou")
    if consonants == 0:
        return False
    return vowels / consonants < 0.25


def repeated_phrases(text: str, url: str = "") -> bool:
    """Same 3+-word phrase appearing 3+ times suggests templated spam."""
    words = _words(text)
    if len(words) < 100:
        return False
    triples = [" ".join(words[i : i + 3]) for i in range(len(words) - 2)]
    counts = Counter(triples)
    return any(c >= 3 for w, c in counts.most_common(5) if len(w) > 15)


ALL_STRATEGIES = [
    excessive_link_density,
    keyword_stuffing,
    all_caps_sections,
    gibberish_detection,
    repeated_phrases,
]
