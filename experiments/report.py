"""Lets a script write its own results into a document, so nobody types a number."""

import re
from pathlib import Path


def replace_block(text: str, name: str, content: str) -> str:
    pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
    text, found = re.subn(pattern, lambda m: m[1] + content.strip() + "\n" + m[2], text, flags=re.S)
    if found != 1:
        raise ValueError(f"expected one block called {name}, found {found}")
    return text


def write_block(path: Path, name: str, content: str) -> None:
    path.write_text(replace_block(path.read_text(encoding="utf-8"), name, content), "utf-8")


def table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|---" + "|---:" * (len(header) - 1) + "|"]
    return "\n".join(lines + ["| " + " | ".join(row) + " |" for row in rows])


def wide_table(header: list[str], rows: list[list[str]]) -> str:
    """The README tables all have three columns of the same widths. Markdown cannot do that."""
    lines = ["<table>", "<tr>"]
    for name, width in zip(header, (180, 330, 330), strict=True):
        lines.append(f'<th width="{width}" align="left">{name}</th>')
    for row in rows:
        lines += ["</tr>", "<tr>", *(f"<td>{cell}</td>" for cell in row)]
    return "\n".join([*lines, "</tr>", "</table>"])
