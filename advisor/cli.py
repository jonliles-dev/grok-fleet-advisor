"""python -m advisor samples/sample_report.json"""

from __future__ import annotations

import argparse
import json
import sys

from . import summarize as summ
from .xai import XaiError


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="grok-fleet-advisor", description=__doc__)
    ap.add_argument("report", help="Path to a jamf-fleet-report/1 JSON file ('-' for stdin)")
    ap.add_argument("--show-prompt", action="store_true", help="Print the prompt instead of calling the API")
    args = ap.parse_args(argv)

    raw = sys.stdin.read() if args.report == "-" else open(args.report).read()
    try:
        report = json.loads(raw)
        if args.show_prompt:
            print(summ.SYSTEM_PROMPT + "\n\n" + summ.build_user_prompt(report))
            return 0
        print(summ.summarize(report))
        return 0
    except (ValueError, XaiError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
