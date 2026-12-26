"""Run the Phase 1 pipeline sequentially and return a failure status if a step fails."""

import argparse
import subprocess
import sys

from .common import ROOT, configure_logging
import logging


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--max-pages", type=int, default=2)
    parser.add_argument("--delay", type=float, default=3.0)
    args = parser.parse_args()
    configure_logging("run_collection")
    steps = [
        ("inspect_dataset", []),
        ("scraper", ["--limit", str(args.limit), "--max-pages", str(args.max_pages), "--delay", str(args.delay)]),
        ("api_collection", []),
    ]
    failed = []
    for name, options in steps:
        logging.info("Starting %s", name)
        result = subprocess.run([sys.executable, "-m", f"acquisition.{name}", *options], cwd=ROOT)
        if result.returncode:
            failed.append(name)
    if failed:
        logging.error("Failed steps: %s", ", ".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
