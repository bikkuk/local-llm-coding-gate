import pytest
from textkit import slugify, paginate, parse_duration

# slugify
@pytest.mark.parametrize("inp,out", [
    ("Hello World", "hello-world"),
    ("  --Hello,   World!!  ", "hello-world"),
    ("Crème Brûlée à la carte", "creme-brulee-a-la-carte"),
    ("Straße über Köln", "strasse-uber-koln"),
    ("C++ & Rust: 2026 edition", "c-rust-2026-edition"),
    ("", ""),
    ("!!!", ""),
    ("already-a-slug", "already-a-slug"),
])
def test_slugify(inp, out):
    assert slugify(inp) == out

def test_slug_cut_at_word():
    t = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu"
    s = slugify(t)
    assert len(s) <= 60 and not s.endswith("-")
    assert s == "alpha-beta-gamma-delta-epsilon-zeta-eta-theta-iota-kappa"

def test_slug_hard_cut():
    assert slugify("a" * 80) == "a" * 60

# paginate
def test_pages():
    items = list(range(1, 8))
    assert paginate(items, 1, 3) == [1, 2, 3]
    assert paginate(items, 2, 3) == [4, 5, 6]
    assert paginate(items, 3, 3) == [7]
    assert paginate(items, 4, 3) == []

@pytest.mark.parametrize("page,per", [(0, 3), (-1, 3), (1, 0), (2, -5)])
def test_paginate_invalid(page, per):
    with pytest.raises(ValueError):
        paginate([1, 2, 3], page, per)

# parse_duration
@pytest.mark.parametrize("inp,out", [
    ("1h30m", 5400), ("2d 4h", 187200), ("45s", 45), ("1h 2m 3s", 3723),
    ("1d2h3m4s", 93784), ("  10m  ", 600), ("90m", 5400),
])
def test_duration_ok(inp, out):
    assert parse_duration(inp) == out

@pytest.mark.parametrize("bad", ["", "   ", "10", "h", "1x", "1h1h", "1m1h", "1h-2m", "1.5h", "abc", "1h 2"])
def test_duration_bad(bad):
    with pytest.raises(ValueError):
        parse_duration(bad)
