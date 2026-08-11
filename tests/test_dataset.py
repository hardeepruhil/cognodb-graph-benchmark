from pathlib import Path

from graphbench.dataset import iter_snap_edges


def test_iter_snap_edges_skips_comments_and_self_loops(tmp_path):
    import gzip

    source = tmp_path / "sample.txt.gz"
    with gzip.open(source, "wt", encoding="utf-8") as handle:
        handle.write("# comment\n")
        handle.write("1 2\n")
        handle.write("2 2\n")
        handle.write("3 4\n")

    assert list(iter_snap_edges(Path(source))) == [(1, 2), (3, 4)]
