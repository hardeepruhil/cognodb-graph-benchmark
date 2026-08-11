from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import csv
import json
import random
import statistics
import threading
import time
import uuid

from .adapters import adapter_for
from .config import Platform
from .dataset import DatasetPaths, load_start_nodes


WORKLOADS = [
    "point_lookup",
    "indexed_lookup",
    "traverse_1hop",
    "traverse_2hop",
    "traverse_3hop",
    "aggregation",
]


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = round((len(ordered) - 1) * q)
    return ordered[index]


def summarize_latencies(values: list[float]) -> dict[str, float | int | None]:
    return {
        "count": len(values),
        "p50_ms": percentile(values, 0.50),
        "p95_ms": percentile(values, 0.95),
        "mean_ms": statistics.mean(values) if values else None,
        "min_ms": min(values) if values else None,
        "max_ms": max(values) if values else None,
    }


def query_params(rng: random.Random, start_nodes: list[int]) -> dict[str, int]:
    node_id = rng.choice(start_nodes)
    lo = rng.choice(start_nodes)
    return {"id": node_id, "lo": lo, "hi": lo + 100}


def load_platform(platform: Platform, dataset: DatasetPaths = DatasetPaths(), batch_size: int = 1000) -> dict:
    adapter = adapter_for(platform)
    try:
        metrics = adapter.load(dataset.nodes_csv, dataset.relationships_csv, batch_size=batch_size)
        return {
            "type": "load",
            "platform_key": platform.key,
            "platform": platform.name,
            "started_at": utc_now(),
            "metrics": metrics,
        }
    finally:
        adapter.close()


def run_platform(
    platform: Platform,
    warmup: int = 10,
    samples: int = 100,
    concurrency: int = 1,
    seed: int = 42,
    dataset: DatasetPaths = DatasetPaths(),
) -> dict:
    adapter = adapter_for(platform)
    start_nodes = load_start_nodes(dataset.start_nodes_txt)
    rng = random.Random(seed)
    errors: list[dict] = []
    run_id = str(uuid.uuid4())

    result = {
        "type": "benchmark",
        "platform_key": platform.key,
        "platform": platform.name,
        "started_at": utc_now(),
        "warmup": warmup,
        "samples": samples,
        "concurrency": concurrency,
        "seed": seed,
        "metrics": {},
        "errors": errors,
    }

    try:
        for workload in WORKLOADS:
            for _ in range(warmup):
                try:
                    adapter.query(workload, query_params(rng, start_nodes))
                except Exception as exc:
                    errors.append({"workload": workload, "phase": "warmup", "error": str(exc)})

            latencies: list[float] = []
            shared_lock = threading.Lock() if platform.kind == "kuzu" else None
            with ThreadPoolExecutor(max_workers=concurrency) as pool:
                if shared_lock:
                    futures = [
                        pool.submit(_timed_workload_shared, adapter, shared_lock, workload, query_params(random.Random(seed + i), start_nodes))
                        for i in range(samples)
                    ]
                else:
                    futures = [
                        pool.submit(_timed_workload, platform, workload, query_params(random.Random(seed + i), start_nodes))
                        for i in range(samples)
                    ]
                for future in as_completed(futures):
                    latency, error = future.result()
                    if error:
                        errors.append({"workload": workload, "phase": "sample", "error": error})
                    else:
                        latencies.append(latency)
            result["metrics"][workload] = summarize_latencies(latencies)

        result["metrics"]["mixed_read_write"] = run_mixed_workload(
            platform=platform,
            shared_adapter=adapter if platform.kind == "kuzu" else None,
            start_nodes=start_nodes,
            samples=samples * max(1, concurrency),
            concurrency=concurrency,
            seed=seed,
            run_id=run_id,
            read_ratio=0.9,
            errors=errors,
        )
        return result
    finally:
        adapter.close()


def _timed_workload(platform: Platform, workload: str, params: dict[str, int]) -> tuple[float | None, str | None]:
    adapter = adapter_for(platform)
    try:
        _, elapsed_ms = adapter.timed_query(workload, params)
        return elapsed_ms, None
    except Exception as exc:
        return None, str(exc)
    finally:
        adapter.close()


def _timed_workload_shared(adapter, lock: threading.Lock, workload: str, params: dict[str, int]) -> tuple[float | None, str | None]:
    started = time.perf_counter()
    try:
        with lock:
            adapter.query(workload, params)
        return (time.perf_counter() - started) * 1000, None
    except Exception as exc:
        return None, str(exc)


def run_mixed_workload(
    platform: Platform,
    shared_adapter,
    start_nodes: list[int],
    samples: int,
    concurrency: int,
    seed: int,
    run_id: str,
    read_ratio: float,
    errors: list[dict],
) -> dict:
    rng = random.Random(seed + 99)
    operations = []
    for i in range(samples):
        is_read = rng.random() < read_ratio
        operations.append((i, is_read, rng.choice(start_nodes), rng.choice(start_nodes)))

    started = time.perf_counter()
    latencies: list[float] = []
    reads = 0
    writes = 0

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        shared_lock = threading.Lock() if shared_adapter else None
        if shared_adapter and shared_lock:
            futures = [pool.submit(_mixed_operation_shared, shared_adapter, shared_lock, op, run_id) for op in operations]
        else:
            futures = [pool.submit(_mixed_operation, platform, op, run_id) for op in operations]
        for future in as_completed(futures):
            latency, kind, error = future.result()
            if error:
                errors.append({"workload": "mixed_read_write", "phase": "sample", "error": error})
                continue
            latencies.append(latency)
            if kind == "read":
                reads += 1
            else:
                writes += 1

    elapsed = time.perf_counter() - started
    summary = summarize_latencies(latencies)
    summary.update(
        {
            "read_ratio": read_ratio,
            "reads": reads,
            "writes": writes,
            "throughput_ops_per_s": len(latencies) / elapsed if elapsed else None,
            "elapsed_s": elapsed,
        }
    )
    return summary


def _mixed_operation(platform: Platform, op: tuple[int, bool, int, int], run_id: str) -> tuple[float | None, str | None, str | None]:
    _, is_read, src, dst = op
    adapter = adapter_for(platform)
    started = time.perf_counter()
    try:
        if is_read:
            adapter.query("traverse_1hop", {"id": src, "lo": src, "hi": src + 100})
            return (time.perf_counter() - started) * 1000, "read", None
        adapter.write_temp(src, dst, run_id)
        return (time.perf_counter() - started) * 1000, "write", None
    except Exception as exc:
        return None, None, str(exc)
    finally:
        adapter.close()


def _mixed_operation_shared(adapter, lock: threading.Lock, op: tuple[int, bool, int, int], run_id: str) -> tuple[float | None, str | None, str | None]:
    _, is_read, src, dst = op
    started = time.perf_counter()
    try:
        with lock:
            if is_read:
                adapter.query("traverse_1hop", {"id": src, "lo": src, "hi": src + 100})
            else:
                adapter.write_temp(src, dst, run_id)
        return (time.perf_counter() - started) * 1000, "read" if is_read else "write", None
    except Exception as exc:
        return None, None, str(exc)


def save_json(payload: dict, out_dir: Path, stem: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{stem}.json"
    path.write_text(json.dumps(payload, indent=2))
    return path


def summarize_results(results_dir: Path = Path("results")) -> dict[str, Path]:
    rows = []
    for path in sorted(results_dir.glob("run_*.json")):
        payload = json.loads(path.read_text())
        for workload, metrics in payload.get("metrics", {}).items():
            rows.append(
                {
                    "platform": payload["platform"],
                    "concurrency": payload["concurrency"],
                    "workload": workload,
                    "count": metrics.get("count"),
                    "p50_ms": metrics.get("p50_ms"),
                    "p95_ms": metrics.get("p95_ms"),
                    "mean_ms": metrics.get("mean_ms"),
                    "throughput_ops_per_s": metrics.get("throughput_ops_per_s"),
                    "errors": len(payload.get("errors", [])),
                    "source_file": path.name,
                }
            )

    summary_csv = results_dir / "summary.csv"
    with summary_csv.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "platform",
                "concurrency",
                "workload",
                "count",
                "p50_ms",
                "p95_ms",
                "mean_ms",
                "throughput_ops_per_s",
                "errors",
                "source_file",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    report_md = results_dir / "report.md"
    report_md.write_text(render_report(rows))
    return {"summary_csv": summary_csv, "report_md": report_md}


def render_report(rows: list[dict]) -> str:
    if not rows:
        return "# CognoDB Assignment 1 Benchmark Report\n\nNo benchmark results have been generated yet.\n"

    lines = [
        "# CognoDB Assignment 1 Benchmark Report",
        "",
        "Generated from raw JSON benchmark runs.",
        "",
        "## Results Matrix",
        "",
        "| Platform | Concurrency | Workload | p50 ms | p95 ms | Throughput ops/s | Errors |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {platform} | {concurrency} | {workload} | {p50} | {p95} | {throughput} | {errors} |".format(
                platform=row["platform"],
                concurrency=row["concurrency"],
                workload=row["workload"],
                p50=format_number(row["p50_ms"]),
                p95=format_number(row["p95_ms"]),
                throughput=format_number(row["throughput_ops_per_s"]),
                errors=row["errors"],
            )
        )

    lines.extend(
        [
            "",
            "## Analysis Notes",
            "",
            "Add interpretation here after reviewing the generated numbers: fastest reads, ingest tradeoffs, concurrency behavior, memory/storage caveats, and any failed queries.",
            "",
            "## Environment",
            "",
            "See `results/environment.md` for client and platform specs.",
        ]
    )
    return "\n".join(lines) + "\n"


def format_number(value) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, (int, float)):
        return f"{value:.3f}"
    return str(value)


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
