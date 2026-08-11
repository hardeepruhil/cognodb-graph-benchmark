# Benchmark Environment

Fill this file after running benchmarks.

| Field | Value |
|---|---|
| Date | |
| Client machine | |
| Client OS | |
| Client CPU/RAM | |
| Client region/network | |
| Dataset relationship cap | |
| Python version | |
| Driver versions | |

## Platform Specs

| Platform | Version | Region | vCPU | RAM | Disk | Notes |
|---|---:|---|---:|---:|---:|---|
| CognoDB Cloud c0 | | remote | 0.5 | 256 MB | 1 GB | Run via Bolt URI `db-79e63903.databases.cognodb.com`; credentials kept in local `.env`. |
| Neo4j | | | | | | |
| Memgraph | | | | | | |
| FalkorDB | | | | | | |
| Kuzu | | local | client CPU | client RAM | local disk | Embedded baseline |

## CognoDB Cloud Notes

CognoDB Cloud was configured through the Neo4j-compatible Bolt driver. Credentials were kept in local `.env`, which is ignored by git. The run produced result files for load, concurrency 1, concurrency 10, and concurrency 40. Several heavier read/concurrent workloads returned dropped-connection errors; these are preserved in the raw JSON files and summarized in `results/summary.csv`.
