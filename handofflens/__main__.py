"""python -m handofflens brief 2016-W19"""

import argparse
import sys

from .analysis import DATA, load
from .brief import write_brief


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="python -m handofflens", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    brief = commands.add_parser("brief", help="write the one-page brief of a week")
    brief.add_argument("week", help="for example 2016-W19")
    brief.add_argument("--log", default=DATA, help="your own event log as CSV")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows would stumble over the icons
    try:
        print(write_brief(load(args.log), args.week), end="")
    except (OSError, ValueError) as problem:
        sys.exit(f"Problem: {problem}")


if __name__ == "__main__":
    main()
