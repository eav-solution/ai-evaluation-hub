import csv
import json
from io import StringIO
from itertools import islice

_DECODER = json.JSONDecoder()
# A spreadsheet runs text starting with these as a formula.
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _csv_unescaped(value):
    """Undo reports.csv_safe, so an exported CSV uploads with its own values."""
    if isinstance(value, str) and value[:1] == "'" and (
        value[1:2] in FORMULA_PREFIXES or value[1:].lstrip()[:1] in FORMULA_PREFIXES
    ):
        return value[1:]
    return value


def _skip_space(text: str, pos: int) -> int:
    while pos < len(text) and text[pos] in " \t\r\n":
        pos += 1
    return pos


def _json_array_items(text: str):
    """Yield the items of a top-level JSON array one at a time, so a caller can
    stop at the row limit without building every item of a huge file."""
    pos = _skip_space(text, 0)
    if text[pos : pos + 1] != "[":
        json.loads(text)  # Invalid JSON raises its own error.
        raise ValueError("JSON dataset must be an array")
    pos = _skip_space(text, pos + 1)
    if text[pos : pos + 1] == "]":
        pos += 1
    else:
        while True:
            item, pos = _DECODER.raw_decode(text, pos)
            yield item
            pos = _skip_space(text, pos)
            if text[pos : pos + 1] == ",":
                pos = _skip_space(text, pos + 1)
            elif text[pos : pos + 1] == "]":
                pos += 1
                break
            else:
                raise json.JSONDecodeError("Expecting ',' or ']'", text, pos)
    if _skip_space(text, pos) != len(text):
        raise json.JSONDecodeError("Extra data", text, pos)


def parse_dataset(data: bytes, format: str, max_rows: int) -> list[dict]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Dataset must be UTF-8 encoded") from exc

    try:
        if format == "csv":
            items = (
                {key: _csv_unescaped(value) for key, value in item.items()}
                for item in csv.DictReader(StringIO(text))
            )
        elif format == "json":
            items = _json_array_items(text)
        elif format == "jsonl":
            items = (json.loads(line) for line in StringIO(text) if line.strip())
        else:
            raise ValueError(f"Unsupported dataset format: {format}")
        # One row past the limit is enough to refuse the file.
        rows = list(islice(items, max_rows + 1))
    except (csv.Error, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid {format.upper()} dataset") from exc

    if not rows:
        raise ValueError("Dataset is empty")
    if len(rows) > max_rows:
        raise ValueError(f"Dataset exceeds {max_rows} rows")
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("Every dataset row must be an object")
    return rows
