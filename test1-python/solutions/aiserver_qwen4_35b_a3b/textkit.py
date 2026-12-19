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
    # lowercase
    text = title.lower()
    # fold accents to ASCII (é -> e, ü -> u; NFKD decomposes, strip marks)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    # special cases NFKD doesn't handle
    text = text.replace("ß", "ss")
    # every run of non [a-z0-9] becomes one hyphen
    text = re.sub(r"[^a-z0-9]+", "-", text)
    # no leading/trailing hyphens
    text = text.strip("-")
    # at most 60 chars: cut at last hyphen at or before position 60
    if len(text) > 60:
        cut = text.rfind("-", 0, 60)  # last hyphen with index < 60
        if cut > 0:
            text = text[:cut]
        else:
            text = text[:60]
    return text


def paginate(items, page, per_page):
    """Return the items on a 1-based `page`.

    - page 1 is the first `per_page` items
    - the last page may be shorter
    - a page past the end returns []
    - page < 1 or per_page < 1 raises ValueError
    """
    if page < 1 or per_page < 1:
        raise ValueError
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
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty duration")
    unit_seconds = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    unit_order = {"d": 0, "h": 1, "m": 2, "s": 3}
    total = 0
    seen = set()
    last_rank = -1
    pos = 0
    while pos < len(text):
        # whitespace between parts is allowed
        if text[pos].isspace():
            pos += 1
            continue
        m = re.match(r"([1-9][0-9]*)([dhms])", text[pos:])
        if not m:
            raise ValueError(f"bad duration near offset {pos}: {text[pos:]!r}")
        value, unit = int(m.group(1)), m.group(2)
        if unit in seen:
            raise ValueError(f"repeated unit: {unit!r}")
        rank = unit_order[unit]
        if rank <= last_rank:
            raise ValueError("units out of order")
        seen.add(unit)
        last_rank = rank
        total += value * unit_seconds[unit]
        pos += m.end()
    return total
