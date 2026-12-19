"""Small text/paging helpers used by the report generator."""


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
    raise NotImplementedError


def paginate(items, page, per_page):
    """Return the items on a 1-based `page`.

    - page 1 is the first `per_page` items
    - the last page may be shorter
    - a page past the end returns []
    - page < 1 or per_page < 1 raises ValueError
    """
    start = page * per_page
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
    raise NotImplementedError
