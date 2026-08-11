from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from .bench import load_platform, run_platform, save_json, summarize_results
from .config import select_platforms
from .dataset import DatasetPaths, prepare_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="CognoDB graph database benchmark harness")
    sub = parser.add_subparsers(dest="command", required=True)

    prepare = sub.add_parser("prepare-dataset", help="Download and transform the SNAP Epinions dataset")
    prepare.add_argument("--max-relationships", type=int, default=150_000)
    prepare.add_argument("--force-download", action="store_true")

    load = sub.add_parser("load", help="Clear and load one or more databases")
    load.add_argument("--database", action="append", dest="databases")
    load.add_argument("--batch-size", type=int, default=1000)
    load.add_argument("--out", type=Path, default=Path("results"))

    run = sub.add_parser("run", help="Run benchmark workloads")
    run.add_argument("--database", action="append", dest="databases")
    run.add_argument("--samples", type=int, default=100)
    run.add_argument("--warmup", type=int, default=10)
    run.add_argument("--concurrency", action="append", type=int, default=None)
    run.add_argument("--seed", type=int, default=42)
    run.add_argument("--out", type=Path, default=Path("results"))

    summarize = sub.add_parser("summarize", help="Create CSV and Markdown summaries from raw JSON")
    summarize.add_argument("--results-dir", type=Path, default=Path("results"))

    args = parser.parse_args()

    if args.command == "prepare-dataset":
        payload = prepare_dataset(max_relationships=args.max_relationships, force_download=args.force_download)
        print(json.dumps(payload, indent=2))
        return

    if args.command == "summarize":
        paths = summarize_results(args.results_dir)
        print(json.dumps({key: str(value) for key, value in paths.items()}, indent=2))
        return

    platforms = select_platforms(args.databases)
    dataset = DatasetPaths()

    if args.command == "load":
        for platform in platforms:
            result = load_platform(platform, dataset=dataset, batch_size=args.batch_size)
            path = save_json(result, args.out, f"load_{slug(platform.key)}")
            print(json.dumps({"platform": platform.name, "result": str(path)}, indent=2))
        return

    if args.command == "run":
        concurrencies = args.concurrency or [1]
        for platform in platforms:
            for concurrency in concurrencies:
                result = run_platform(
                    platform,
                    warmup=args.warmup,
                    samples=args.samples,
                    concurrency=concurrency,
                    seed=args.seed,
                    dataset=dataset,
                )
                stem = f"run_{slug(platform.key)}_c{concurrency}"
                path = save_json(result, args.out, stem)
                print(json.dumps({"platform": platform.name, "concurrency": concurrency, "result": str(path)}, indent=2))


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


if __name__ == "__main__":
    main()
