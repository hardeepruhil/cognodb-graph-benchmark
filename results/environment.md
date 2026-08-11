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
| CognoDB Cloud c0 | not benchmarked | us-east4 | 0.5 | 256 MB | 1 GB | Instance creation failed because us-east4 was at capacity. |
| Neo4j | | | | | | |
| Memgraph | | | | | | |
| FalkorDB | | | | | | |
| Kuzu | | local | client CPU | client RAM | local disk | Embedded baseline |

## CognoDB Cloud Caveat

CognoDB Cloud was not benchmarked because the CognoDB console returned: "region us-east4 is at capacity; try again later or choose another region."

During this run, the console did not provide an available way to change the region. The benchmark harness includes CognoDB support and can run once an instance is available.
