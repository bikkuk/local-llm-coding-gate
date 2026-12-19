from textkit import slugify, paginate, parse_duration


def test_slug_basic():
    assert slugify("Hello World") == "hello-world"


def test_paginate_first_page():
    assert paginate([1, 2, 3, 4, 5], 1, 2) == [1, 2]


def test_duration_basic():
    assert parse_duration("1h30m") == 5400
