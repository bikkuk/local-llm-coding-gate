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
    if not isinstance(title, str):
        title = str(title)
    s = title.lower().replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > 60:
        cut = s[:61].rfind("-")
        s = s[:cut] if cut != -1 else s[:60]
    return s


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
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty duration")
    parts = re.findall(r"\d+[a-zA-Z]+", text)
    if not parts or re.sub(r"\d+[a-zA-Z]+", "", text).strip():
        raise ValueError("invalid duration: %r" % (text,))
    total = 0
    prev_rank = -1
    units = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    ranks = {"d": 0, "h": 1, "m": 2, "s": 3}
    for part in parts:
        number, unit = part[:-1], part[-1]
        value = int(number)
        if value < 1 or unit not in units:
            raise ValueError("invalid part: %r" % (part,))
        if ranks[unit] <= prev_rank:
            raise ValueError("units must be descending, at most once each")
        prev_rank = ranks[unit]
        total += value * units[unit]
    return total
