import pytest


@pytest.mark.parametrize(
    ("format", "data"),
    [
        ("csv", b"question,answer\nWhat?,This.\n"),
        ("json", b'[{"question":"What?","answer":"This."}]'),
        ("jsonl", b'{"question":"What?"}\n{"question":"Why?"}\n'),
    ],
)
def test_parse_supported_formats(format, data):
    from app.datasets import parse_dataset

    rows = parse_dataset(data, format, 10)
    assert rows[0]["question"] == "What?"


@pytest.mark.parametrize(
    ("format", "data"),
    [
        ("json", b"{bad"),
        ("jsonl", b'{"ok": 1}\n{bad'),
        ("json", b'["not-an-object"]'),
        ("csv", b""),
    ],
)
def test_parse_rejects_invalid_datasets(format, data):
    from app.datasets import parse_dataset

    with pytest.raises(ValueError):
        parse_dataset(data, format, 10)


def test_parse_rejects_row_limit():
    from app.datasets import parse_dataset

    with pytest.raises(ValueError, match="2 rows"):
        parse_dataset(b"a\n1\n2\n3\n", "csv", 2)


@pytest.mark.parametrize(
    ("format", "data"),
    [
        ("jsonl", b'{"a":1}\n{"a":2}\n{"a":3}\n{bad'),
        ("json", b'[{"a":1},{"a":2},{"a":3},{bad'),
    ],
)
def test_parse_stops_at_the_row_limit(format, data):
    """Rows past the limit are never parsed: the broken tail goes unread."""
    from app.datasets import parse_dataset

    with pytest.raises(ValueError, match="exceeds 2 rows"):
        parse_dataset(data, format, 2)


@pytest.mark.parametrize(
    "data",
    [b' [ {"a": 1} , {"a": [2, 3]} ] \n', b"[]", b'[{"a":1}] x', b'[{"a":1},]', b'{"a":1}'],
)
def test_parse_json_array_matches_json_loads(data):
    import json

    from app.datasets import parse_dataset

    try:
        expected = json.loads(data)
    except json.JSONDecodeError:
        expected = None
    if isinstance(expected, list) and expected:
        assert parse_dataset(data, "json", 10) == expected
    else:
        with pytest.raises(ValueError):
            parse_dataset(data, "json", 10)
