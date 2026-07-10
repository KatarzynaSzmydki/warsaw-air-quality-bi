import argparse
from pathlib import Path

from . import land, load


def main() -> None:
    parser = argparse.ArgumentParser(prog="warsaw_aq")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("land", help="Fetch the current Warsaw snapshot from GIOS to raw JSON")

    load_parser = subparsers.add_parser("load", help="Load a landed raw JSON snapshot into DuckDB")
    load_parser.add_argument(
        "--run-dir",
        type=Path,
        default=None,
        help="Snapshot directory to load (defaults to the most recent one under data/raw)",
    )

    subparsers.add_parser("run", help="Land a new snapshot and load it into DuckDB")

    args = parser.parse_args()

    if args.command == "land":
        land.land_current_snapshot()
    elif args.command == "load":
        if args.run_dir is not None:
            load.load_snapshot(args.run_dir)
        else:
            load.load_latest_snapshot()
    elif args.command == "run":
        run_dir = land.land_current_snapshot()
        load.load_snapshot(run_dir)


if __name__ == "__main__":
    main()
