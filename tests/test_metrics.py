from graphbench.bench import percentile, summarize_latencies


def test_percentile_uses_nearest_rank():
    values = [10.0, 20.0, 30.0, 40.0, 50.0]
    assert percentile(values, 0.50) == 30.0
    assert percentile(values, 0.95) == 50.0


def test_summarize_empty_latencies():
    summary = summarize_latencies([])
    assert summary["count"] == 0
    assert summary["p50_ms"] is None
