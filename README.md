# CognoDB Cloud Graph Benchmark

This repository is a reproducible benchmark submission for the CognoDB Assignment 1 prompt. It benchmarks CognoDB Cloud and graph database alternatives using the same public dataset, loader, client machine, query shapes, warmup policy, and measurement code.

The harness is ready to run. It intentionally does not invent cloud numbers; put real credentials in `.env`, run the commands below, then commit the generated `results/` artifacts.

## Databases Compared

| Platform | Adapter | Notes |
|---|---|---|
| CognoDB Cloud c0 | Neo4j Bolt/Cypher | Required target, uses `bolt+s://...` and user `cognodb`. |
| Neo4j | Neo4j Bolt/Cypher | AuraDB or local Docker. |
| Memgraph | Neo4j Bolt/Cypher | Cloud or local Docker. |
| FalkorDB | Redis/FalkorDB Cypher | Cloud or local Docker. |
| Kuzu | Embedded Cypher-like engine | Local embedded baseline, capped by client resources. |

## Dataset

The benchmark uses the public SNAP `soc-Epinions1` directed trust graph:

- Source: https://snap.stanford.edu/data/soc-Epinions1.html
- Raw download: https://snap.stanford.edu/data/soc-Epinions1.txt.gz
- Published size: 75,879 nodes and 508,837 directed edges

By default the prep command uses the first 150,000 relationships after comment removal, which satisfies the 100,000 relationship requirement while staying friendly to small free tiers. Use `--max-relationships 508837` to run the full dataset.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m graphbench.cli prepare-dataset --max-relationships 150000
docker compose up -d neo4j memgraph falkordb
python -m graphbench.cli load --database neo4j --database memgraph --database falkordb --database kuzu
python -m graphbench.cli run --database neo4j --database memgraph --database falkordb --database kuzu --samples 100 --warmup 10 --concurrency 1 --concurrency 10 --concurrency 40
python -m graphbench.cli summarize
```

For CognoDB Cloud, create a free c0 instance, then set `COGNODB_URI`, `COGNODB_USER=cognodb`, and `COGNODB_PASSWORD` in `.env`. Do not commit `.env`.

## Commands

Prepare the public dataset:

```bash
python -m graphbench.cli prepare-dataset --max-relationships 150000
```

Load one or more databases:

```bash
python -m graphbench.cli load --database cognodb --database neo4j
```

Run latency and mixed workload benchmarks:

```bash
python -m graphbench.cli run --database cognodb --database neo4j --samples 300 --warmup 30 --concurrency 1 --concurrency 10 --concurrency 40
```

Create `results/summary.csv` and `results/report.md`:

```bash
python -m graphbench.cli summarize
```

## Methodology

Fairness rules used by this project:

- Same logical graph: `Person(id)` nodes and directed `TRUSTS` relationships.
- Same client machine, network, dataset size, warmup count, sample count, and query intent.
- Same or closest possible resources. CognoDB c0 is recorded as 0.5 vCPU, 256 MB RAM, and 1 GB disk; local Docker services are constrained to roughly the same memory where possible.
- Same workload families: ingest, point lookup, indexed/range lookup, 1/2/3-hop traversal, aggregation, and mixed concurrent read/write traffic.
- Warmup runs are separated from measured samples.
- Errors and caveats are preserved in the raw JSON rather than hidden.

## Required Metrics Covered

| Requirement | Output |
|---|---|
| Ingest throughput | `load_*.json`: nodes/sec, relationships/sec, total load time |
| 1/2/3-hop traversal p50/p95 | `run_*.json` and `summary.csv` |
| Point and indexed lookup p50/p95 | `run_*.json` and `summary.csv` |
| Aggregation p50/p95 | `run_*.json` and `summary.csv` |
| Mixed concurrent read/write throughput | `mixed_read_write` in `run_*.json` |
| Footprint/specs | Fill `results/environment.md` after each platform run |

## Results

The benchmark run completed for CognoDB Cloud, Neo4j, Memgraph, FalkorDB, and Kuzu. CognoDB Cloud was measured through the same Bolt/Cypher adapter used for Neo4j and Memgraph.

Raw JSON results are checked into `results/`, the machine-readable matrix is in `results/summary.csv`, and the formatted matrix is in `results/report.md`.

### Ingest Results

| Platform | Nodes | Relationships | Load time s | Nodes/s | Relationships/s |
|---|---:|---:|---:|---:|---:|
| CognoDB Cloud | 16,232 | 150,000 | 48.586 | 334.1 | 3,087.3 |
| FalkorDB | 16,232 | 150,000 | 5.828 | 2,785.3 | 25,739.3 |
| Kuzu | 16,232 | 150,000 | 0.115 | 141,635.2 | 1,308,851.5 |
| Memgraph | 16,232 | 150,000 | 1.690 | 9,603.6 | 88,747.1 |
| Neo4j | 16,232 | 150,000 | 7.760 | 2,091.8 | 19,330.2 |

### Detailed Results Matrix

See `results/report.md` for the full p50/p95 latency matrix across point lookup, indexed lookup, 1-hop, 2-hop, 3-hop traversal, aggregation, and mixed read/write workloads at concurrency 1, 10, and 40. See `results/summary.csv` for the same table in CSV form.

### Analysis

Kuzu had the fastest ingest because it is an embedded local engine and avoids network/server round trips during load. That makes it a useful baseline, but not a perfect cloud-service comparison. Among the server-backed systems, Memgraph had the strongest local ingest, followed by FalkorDB and Neo4j. CognoDB Cloud loaded the same graph more slowly, which is expected to include remote network latency and free-tier resource limits.

For traversal-heavy workloads, especially 3-hop traversals, latency rose sharply at higher concurrency for all server-based systems because the query fanout expands quickly on the Epinions trust graph. CognoDB completed point lookup, indexed lookup, 1-hop, and 2-hop samples, but several heavier traversal, aggregation, and high-concurrency operations produced dropped-connection errors. FalkorDB was very fast at concurrency 1 and 10, but at concurrency 40 it returned `Max pending queries exceeded`; these errors are preserved in the raw result files and shown in the results matrix.

The report only includes result files that were actually generated; no measurements are fabricated.

## Repository Contents

The repository includes the benchmark harness, loaders, workload runner, local orchestration, raw result JSON files, a generated CSV summary, and a Markdown report. Secrets are intentionally excluded; `.env.example` documents the expected configuration keys, while `.env` is ignored locally.

## Known Limitations

- CognoDB Cloud was run against a remote c0 instance, so network latency and free-tier connection/resource limits are part of the measured result.
- Docker memory limits on macOS are approximate and depend on Docker Desktop settings.
- Kuzu is embedded, so it measures local engine behavior rather than a networked cloud service.
- Query languages are normalized by intent, but optimizers and supported Cypher dialects differ.
- CognoDB Cloud and FalkorDB both returned errors under heavier workloads/concurrency; those failures are kept in the raw results and visible in the matrix.
