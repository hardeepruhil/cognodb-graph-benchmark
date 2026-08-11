# CognoDB Assignment 1 Benchmark Report

Generated from raw JSON benchmark runs.

## Results Matrix

| Platform | Concurrency | Workload | p50 ms | p95 ms | Throughput ops/s | Errors |
|---|---:|---|---:|---:|---:|---:|
| CognoDB Cloud | 1 | point_lookup | 1499.034 | 1565.041 |  | 35 |
| CognoDB Cloud | 1 | indexed_lookup | 1506.804 | 1618.134 |  | 35 |
| CognoDB Cloud | 1 | traverse_1hop | 1507.817 | 1614.105 |  | 35 |
| CognoDB Cloud | 1 | traverse_2hop | 1571.122 | 2137.964 |  | 35 |
| CognoDB Cloud | 1 | traverse_3hop |  |  |  | 35 |
| CognoDB Cloud | 1 | aggregation | 1623.185 | 1683.169 |  | 35 |
| CognoDB Cloud | 1 | mixed_read_write | 1500.747 | 1648.300 | 0.655 | 35 |
| CognoDB Cloud | 10 | point_lookup | 1509.760 | 2533.702 |  | 180 |
| CognoDB Cloud | 10 | indexed_lookup | 1516.821 | 2533.018 |  | 180 |
| CognoDB Cloud | 10 | traverse_1hop | 1505.855 | 2504.697 |  | 180 |
| CognoDB Cloud | 10 | traverse_2hop | 1592.935 | 2440.993 |  | 180 |
| CognoDB Cloud | 10 | traverse_3hop |  |  |  | 180 |
| CognoDB Cloud | 10 | aggregation |  |  |  | 180 |
| CognoDB Cloud | 10 | mixed_read_write | 1505.134 | 1582.521 | 0.839 | 180 |
| CognoDB Cloud | 40 | point_lookup | 1512.721 | 1824.182 |  | 212 |
| CognoDB Cloud | 40 | indexed_lookup | 1519.612 | 2296.909 |  | 212 |
| CognoDB Cloud | 40 | traverse_1hop | 1572.744 | 1814.412 |  | 212 |
| CognoDB Cloud | 40 | traverse_2hop | 1639.351 | 1783.074 |  | 212 |
| CognoDB Cloud | 40 | traverse_3hop |  |  |  | 212 |
| CognoDB Cloud | 40 | aggregation |  |  |  | 212 |
| CognoDB Cloud | 40 | mixed_read_write |  |  | 0.000 | 212 |
| FalkorDB | 1 | point_lookup | 0.877 | 1.288 |  | 0 |
| FalkorDB | 1 | indexed_lookup | 0.907 | 0.988 |  | 0 |
| FalkorDB | 1 | traverse_1hop | 0.942 | 1.363 |  | 0 |
| FalkorDB | 1 | traverse_2hop | 1.239 | 2.034 |  | 0 |
| FalkorDB | 1 | traverse_3hop | 26.427 | 115.790 |  | 0 |
| FalkorDB | 1 | aggregation | 20.034 | 21.968 |  | 0 |
| FalkorDB | 1 | mixed_read_write | 0.945 | 1.113 | 843.176 | 0 |
| FalkorDB | 10 | point_lookup | 3.174 | 11.429 |  | 0 |
| FalkorDB | 10 | indexed_lookup | 5.170 | 8.173 |  | 0 |
| FalkorDB | 10 | traverse_1hop | 3.987 | 5.887 |  | 0 |
| FalkorDB | 10 | traverse_2hop | 4.307 | 7.095 |  | 0 |
| FalkorDB | 10 | traverse_3hop | 89.981 | 261.799 |  | 0 |
| FalkorDB | 10 | aggregation | 58.343 | 73.372 |  | 0 |
| FalkorDB | 10 | mixed_read_write | 3.784 | 5.337 | 2347.042 | 0 |
| FalkorDB | 40 | point_lookup | 13.588 | 18.275 |  | 100 |
| FalkorDB | 40 | indexed_lookup | 8.839 | 13.573 |  | 100 |
| FalkorDB | 40 | traverse_1hop | 8.144 | 12.754 |  | 100 |
| FalkorDB | 40 | traverse_2hop | 13.263 | 17.841 |  | 100 |
| FalkorDB | 40 | traverse_3hop | 212.952 | 385.368 |  | 100 |
| FalkorDB | 40 | aggregation | 176.647 | 228.623 |  | 100 |
| FalkorDB | 40 | mixed_read_write | 13.991 | 24.676 | 2472.894 | 100 |
| Kuzu | 1 | point_lookup | 0.159 | 0.224 |  | 0 |
| Kuzu | 1 | indexed_lookup | 0.319 | 0.401 |  | 0 |
| Kuzu | 1 | traverse_1hop | 0.273 | 0.446 |  | 0 |
| Kuzu | 1 | traverse_2hop | 0.836 | 0.908 |  | 0 |
| Kuzu | 1 | traverse_3hop | 2.187 | 4.727 |  | 0 |
| Kuzu | 1 | aggregation | 1.237 | 1.398 |  | 0 |
| Kuzu | 1 | mixed_read_write | 0.385 | 0.523 | 35.994 | 0 |
| Kuzu | 10 | point_lookup | 60.468 | 227.784 |  | 0 |
| Kuzu | 10 | indexed_lookup | 50.045 | 164.419 |  | 0 |
| Kuzu | 10 | traverse_1hop | 52.651 | 169.052 |  | 0 |
| Kuzu | 10 | traverse_2hop | 53.181 | 192.815 |  | 0 |
| Kuzu | 10 | traverse_3hop | 63.582 | 223.832 |  | 0 |
| Kuzu | 10 | aggregation | 51.738 | 246.575 |  | 0 |
| Kuzu | 10 | mixed_read_write | 61.386 | 233.095 | 30.792 | 0 |
| Kuzu | 40 | point_lookup | 3.508 | 4.643 |  | 0 |
| Kuzu | 40 | indexed_lookup | 5.962 | 8.391 |  | 0 |
| Kuzu | 40 | traverse_1hop | 7.486 | 12.646 |  | 0 |
| Kuzu | 40 | traverse_2hop | 26.064 | 26.518 |  | 0 |
| Kuzu | 40 | traverse_3hop | 73.365 | 76.964 |  | 0 |
| Kuzu | 40 | aggregation | 26.018 | 28.010 |  | 0 |
| Kuzu | 40 | mixed_read_write | 25.544 | 39.929 | 1535.091 | 0 |
| Memgraph | 1 | point_lookup | 1.534 | 3.504 |  | 0 |
| Memgraph | 1 | indexed_lookup | 1.466 | 1.701 |  | 0 |
| Memgraph | 1 | traverse_1hop | 1.523 | 1.857 |  | 0 |
| Memgraph | 1 | traverse_2hop | 1.860 | 2.906 |  | 0 |
| Memgraph | 1 | traverse_3hop | 25.692 | 109.062 |  | 0 |
| Memgraph | 1 | aggregation | 17.408 | 18.735 |  | 0 |
| Memgraph | 1 | mixed_read_write | 1.427 | 1.800 | 558.037 | 0 |
| Memgraph | 10 | point_lookup | 11.452 | 17.729 |  | 0 |
| Memgraph | 10 | indexed_lookup | 6.630 | 9.570 |  | 0 |
| Memgraph | 10 | traverse_1hop | 7.194 | 12.274 |  | 0 |
| Memgraph | 10 | traverse_2hop | 9.336 | 13.735 |  | 0 |
| Memgraph | 10 | traverse_3hop | 92.094 | 250.448 |  | 0 |
| Memgraph | 10 | aggregation | 52.959 | 72.358 |  | 0 |
| Memgraph | 10 | mixed_read_write | 8.395 | 14.067 | 1036.867 | 0 |
| Memgraph | 40 | point_lookup | 23.132 | 39.824 |  | 0 |
| Memgraph | 40 | indexed_lookup | 22.825 | 40.974 |  | 0 |
| Memgraph | 40 | traverse_1hop | 26.673 | 44.911 |  | 0 |
| Memgraph | 40 | traverse_2hop | 27.053 | 43.101 |  | 0 |
| Memgraph | 40 | traverse_3hop | 332.268 | 694.125 |  | 0 |
| Memgraph | 40 | aggregation | 178.577 | 317.630 |  | 0 |
| Memgraph | 40 | mixed_read_write | 35.954 | 60.954 | 998.715 | 0 |
| Neo4j | 1 | point_lookup | 3.604 | 8.159 |  | 0 |
| Neo4j | 1 | indexed_lookup | 3.230 | 5.791 |  | 0 |
| Neo4j | 1 | traverse_1hop | 3.753 | 6.747 |  | 0 |
| Neo4j | 1 | traverse_2hop | 4.731 | 19.323 |  | 0 |
| Neo4j | 1 | traverse_3hop | 48.447 | 197.386 |  | 0 |
| Neo4j | 1 | aggregation | 18.102 | 22.049 |  | 0 |
| Neo4j | 1 | mixed_read_write | 2.495 | 4.259 | 116.041 | 0 |
| Neo4j | 10 | point_lookup | 10.120 | 29.826 |  | 0 |
| Neo4j | 10 | indexed_lookup | 10.334 | 19.756 |  | 0 |
| Neo4j | 10 | traverse_1hop | 9.445 | 13.132 |  | 0 |
| Neo4j | 10 | traverse_2hop | 13.007 | 55.605 |  | 0 |
| Neo4j | 10 | traverse_3hop | 173.016 | 710.991 |  | 0 |
| Neo4j | 10 | aggregation | 67.401 | 97.361 |  | 0 |
| Neo4j | 10 | mixed_read_write | 8.576 | 19.773 | 765.233 | 0 |
| Neo4j | 40 | point_lookup | 34.787 | 65.675 |  | 0 |
| Neo4j | 40 | indexed_lookup | 30.728 | 49.819 |  | 0 |
| Neo4j | 40 | traverse_1hop | 24.675 | 36.212 |  | 0 |
| Neo4j | 40 | traverse_2hop | 46.441 | 61.254 |  | 0 |
| Neo4j | 40 | traverse_3hop | 800.579 | 2274.914 |  | 0 |
| Neo4j | 40 | aggregation | 253.819 | 351.158 |  | 0 |
| Neo4j | 40 | mixed_read_write | 35.647 | 68.594 | 976.841 | 0 |

## Analysis Notes

Add interpretation here after reviewing the generated numbers: fastest reads, ingest tradeoffs, concurrency behavior, memory/storage caveats, and any failed queries.

## Environment

See `results/environment.md` for client and platform specs.
