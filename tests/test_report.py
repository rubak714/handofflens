import re
from pathlib import Path

import pytest

from experiments.report import replace_block, table


def test_only_the_named_block_changes():
    text = "a\n<!-- one:start -->\nold\n<!-- one:end -->\nb\n"
    assert replace_block(text, "one", "new") == "a\n<!-- one:start -->\nnew\n<!-- one:end -->\nb\n"


def test_a_missing_block_is_an_error():
    with pytest.raises(ValueError, match="two"):
        replace_block("no block here", "two", "new")


def test_table():
    assert table(["A", "B"], [["x", "1"]]) == "| A | B |\n|---|---:|\n| x | 1 |"


def test_all_wide_tables_have_three_columns_of_the_same_width():
    text = Path("README.md").read_text(encoding="utf-8")
    tables = re.findall(r"<table>.*?</table>", text, flags=re.S)
    assert tables
    for found in tables:
        assert re.findall(r'width="(\d+)"', found) == ["180", "330", "330"]
