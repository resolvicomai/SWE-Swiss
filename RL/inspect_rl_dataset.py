#!/usr/bin/env python3
"""Preview the public SWE-Swiss repair RL dataset."""

import argparse
import itertools
import json
from collections.abc import Mapping, Sequence


DEFAULT_DATASET = "SWE-Swiss/SWESwiss-Repair-RL-SWEGym-SWESmith-12K"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Inspect a small slice of the SWE-Swiss repair RL dataset."
    )
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument("--split", default="train")
    parser.add_argument("--rows", type=int, default=3)
    parser.add_argument("--max-chars", type=int, default=500)
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download a map-style dataset slice instead of streaming rows.",
    )
    return parser.parse_args()


def compact(value, max_chars):
    if isinstance(value, str):
        return value[:max_chars] + ("..." if len(value) > max_chars else "")
    if isinstance(value, Mapping):
        return {key: compact(val, max_chars) for key, val in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (bytes, bytearray)):
        return [compact(item, max_chars) for item in value[:3]]
    return value


def main():
    args = parse_args()

    try:
        from datasets import load_dataset
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "Missing dependency: install with `pip install -r RL/requirements.txt`."
        ) from exc

    row_count = max(args.rows, 1)
    if args.download:
        dataset = load_dataset(args.dataset, split=f"{args.split}[:{row_count}]")
        rows = list(dataset)
        columns = list(dataset.column_names)
    else:
        dataset = load_dataset(args.dataset, split=args.split, streaming=True)
        rows = list(itertools.islice(dataset, row_count))
        columns = list(rows[0].keys()) if rows else []

    summary = {
        "dataset": args.dataset,
        "split": args.split,
        "streaming": not args.download,
        "preview_rows": len(rows),
        "columns": columns,
    }
    print(json.dumps(summary, indent=2))

    for index, row in enumerate(rows):
        print(f"\n# row {index}")
        print(json.dumps(compact(row, args.max_chars), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
