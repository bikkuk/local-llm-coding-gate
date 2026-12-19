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
    import unicodedata
    import re

    # Handle empty or all-symbol input
    if not title or not any(c.isalnum() for c in title):
        return ""

    # Lowercase
    title = title.lower()

    # Fold accented letters to plain ASCII using NFKD normalization
    # NFKD decomposes characters like é → e + combining acute accent
    title = unicodedata.normalize("NFKD", title)

    # Remove combining characters (marks above/below letters)
    title = "".join(c for c in title if not unicodedata.combining(c))

    # Handle ß → ss (NFKD may not decompose this)
    title = title.replace("ß", "ss")

    # Every run of characters that are not a-z or 0-9 becomes ONE hyphen
    title = re.sub(r"[^a-z0-9]+", "-", title)

    # Strip leading or trailing hyphens
    title = title.strip("-")

    # At most 60 characters; if longer, cut at the last hyphen at or before
    # position 60 so no word is split (if there is no hyphen, hard-cut at 60)
    if len(title) > 60:
        truncate_point = title[:60].rfind("-")
        if truncate_point >= 0:
            title = title[:truncate_point]
        else:
            title = title[:60]

    # Final strip in case truncation left a trailing hyphen
    title = title.strip("-")

    # Empty check after all processing
    if not title:
        return ""

    return title


def paginate(items, page, per_page):
    """Return the items on a 1-based `page`.

    - page 1 is the first `per_page` items
    - the last page may be shorter
    - a page past the end returns []
    - page < 1 or per_page < 1 raises ValueError
    """
    if page < 1 or per_page < 1:
        raise ValueError

    # Fix: pages are 1-based, so (page-1) * per_page gives the correct start index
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
    import re

    # Empty string raises ValueError
    if not text or not text.strip():
        raise ValueError

    # Remove all whitespace (whitespace between parts is allowed)
    text_clean = "".join(text.split())

    # Find all tokens of (positive integer)(unit)
    tokens = list(re.finditer(r"(\d+)([dhms])", text_clean))

    # No valid tokens found
    if not tokens:
        raise ValueError

    # Check that the entire cleaned string is consumed by tokens (no stray chars)
    consumed = "".join(m.group(1) + m.group(2) for m in tokens)
    if consumed != text_clean:
        raise ValueError

    # Validate tokens: positive integers, at-most-once units, descending order
    seen_units = set()
    prev_rank = -1
    ranks = {"d": 0, "h": 1, "m": 2, "s": 3}

    for match in tokens:
        num = int(match.group(1))
        unit = match.group(2)

        # Each part must be a positive integer
        if num <= 0:
            raise ValueError

        # Each unit at most once
        if unit in seen_units:
            raise ValueError
        seen_units.add(unit)

        # Units must appear in descending order (d, h, m, s)
        rank = ranks[unit]
        if rank <= prev_rank:
            raise ValueError
        prev_rank = rank

    # Calculate total seconds
    durations = {"d": 86400, "h": 3600, "m": 60, "s": 1}
    total = sum(durations[match.group(2)] * int(match.group(1)) for match in tokens)

    return total
