import argparse
import json
from pathlib import Path

from . import config
from .build import build
from .toc import PipelineError


def main():
    parser = argparse.ArgumentParser(prog="python -m jp_pipeline", description=__doc__)
    parser.add_argument("--pdf", type=Path, default=config.DEFAULT_PDF)
    parser.add_argument("--out", type=Path, default=config.DEFAULT_OUT)
    parser.add_argument(
        "--skip-hash-check",
        action="store_true",
        help="accept a file other than the audited one (used for synthetic tests)",
    )
    args = parser.parse_args()
    try:
        report = build(args.pdf, args.out, verify_source=not args.skip_hash_check)
    except PipelineError as error:
        raise SystemExit(f"STOPPED, no SQL written: {error}")
    print(json.dumps(report, indent=2))
    print(f"SQL for review: {args.out / 'import.sql'}")


if __name__ == "__main__":
    main()
