"""Small text/paging helpers used by the report generator."""

import re
import unicodedata


def slugify(title):
    """Turn a title into a URL slug.

    Rules:
    - lowercase
    - accented letters folded to plain ASCII (e -> e for "é", "ß" -> "ss", "ü" -> "u")
    - every run of characters that are not a-z or 0-9 becomes ONE hyphen
    - no leading or trailing hyphens
    - at most 60 characters; if longer, cut at the last hyphen at or before
      position 60 so no word is split (if there is no hyphen, hard-cut at 60)
    - empty or all-symbol input returns "" (empty string)
    """
    text = title.lower()
    text = text.replace("ß", "ss")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(slug) > 60:
        head = slug[:60]
        cut = head.rfind("-")
        slug = head[: cut + 1] if cut != -1 else head
    return slug


def paginate(items, page, per_page):
    """Return the items on a 1-based `page`.

    - page 1 is the first `per_page` items
    - the last page may be shorter
    - a page past the end returns []
    - page < 1 or per_page < 1 raises ValueError
    """
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be >= 1")
    start = (page - 1) * per_page
    return items[start:start + per_page]


def parse_duration(text):
    """Parse a duration like "1h30m", "2d 4h", "45s", "1h 2m 3s" into seconds (int).

    - units: d (86400), h (3600), m (60), s (1)
    - each part is a positive integer followed by one unit
    - whitespace between parts is allowed
    - units must appear in descending order (d, h, m, s) and at most once each
    - anything else (empty string, unknown unit, missing number, repeated or
      out-of-order unit, stray characters) raises ValueError
    """
    if not isinstance(text, str):
        raise ValueError("duration must be a string")
    text = text.strip()
    if not text:
        raise ValueError("empty duration")
    parts = re.findall(r"(\d+)([a-z])", text)
    if "".join(num + unit for num, unit in parts) != re.sub(r"\s+", "", text):
        raise ValueError("invalid duration: %r" % (text,))
    total = 0
    prev_rank = -1
    for number, unit in parts:
        value = int(number)
        if value <= 0:
            raise ValueError("duration parts must be positive: %r" % (number,))
        if unit not in _UNIT_SECONDS:
            raise ValueError("unknown unit: %r" % (unit,))
        rank = _UNIT_ORDER[unit]
        if rank <= prev_rank:
            raise ValueError(
                "units must appear in descending order, once each: %r" % (unit,)
            )
        prev_rank = rank
        total += value * _UNIT_SECONDS[unit]
    return total


_UNIT_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_UNIT_ORDER = {"d": 0, "h": 1, "m": 2, "s": 3}
