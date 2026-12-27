"""The documents have to match the data and each other."""

import re
from pathlib import Path
from urllib.parse import unquote

import pytest

from experiments import run
from experiments.report import replace_block
from handofflens import analysis

PAGES = [*Path().glob("*.md"), *Path("docs").rglob("*.md")]


def jump_targets(page: Path) -> set[str]:
    """GitHub builds them from the titles: small letters, no signs, spaces become dashes."""
    titles = re.findall(r"^#+ (.+)$", page.read_text(encoding="utf-8"), flags=re.M)
    # \ufe0f is the invisible second half of some icons. GitHub keeps it.
    return {re.sub(r"[^\w\ufe0f -]", "", title.lower()).replace(" ", "-") for title in titles}


def test_the_tables_are_up_to_date():
    steps = analysis.add_steps(analysis.load())
    page = run.PAGE.read_text(encoding="utf-8")
    for name, experiment in run.EXPERIMENTS.items():
        assert replace_block(page, name, experiment(steps)) == page, "python -m experiments.run"
    readme = run.README.read_text(encoding="utf-8")
    assert replace_block(readme, "results", run.results(steps)) == readme


@pytest.mark.parametrize("page", PAGES, ids=str)
def test_every_link_leads_somewhere(page):
    text = page.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text):
        if link.startswith("http"):
            continue
        name, _, jump = link.partition("#")
        target = page.parent / name if name else page
        assert target.exists(), link
        assert not jump or unquote(jump) in jump_targets(target), link
