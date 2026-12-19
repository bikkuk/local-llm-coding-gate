import re, unicodedata
def slugify(title):
    t = title.replace("ß", "ss").replace("ẞ", "ss")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    if len(s) > 60:
        cut = s.rfind("-", 0, 61)
        s = s[:cut] if cut > 0 else s[:60]
        s = s.strip("-")
    return s
def paginate(items, page, per_page):
    if page < 1 or per_page < 1: raise ValueError
    start = (page - 1) * per_page
    return items[start:start + per_page]
def parse_duration(text):
    t = text.strip()
    m = re.fullmatch(r"(?:(\d+)d\s*)?(?:(\d+)h\s*)?(?:(\d+)m\s*)?(?:(\d+)s)?", t)
    if not t or not m or not any(m.groups()) or t[-1].isdigit(): raise ValueError(text)
    d, h, mi, s = (int(g) if g else 0 for g in m.groups())
    return d*86400 + h*3600 + mi*60 + s
