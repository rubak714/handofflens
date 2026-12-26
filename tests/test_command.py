"""Run the command the way a person would."""

import subprocess
import sys


def run(*args):
    return subprocess.run(
        [sys.executable, "-m", "handofflens", *args], capture_output=True, encoding="utf-8"
    )


def test_the_brief_of_a_real_week():
    result = run("brief", "2016-W19")
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("# Handoff brief, week 19 of 2016")
    assert "To decide this week" in result.stdout


def test_a_problem_is_one_line_not_a_traceback():
    for args in (["2016-W09"], ["nonsense"], ["2016-W19", "--log", "missing.csv"]):
        result = run("brief", *args)
        assert result.returncode == 1
        assert result.stderr.startswith("Problem:")
        assert "Traceback" not in result.stderr
