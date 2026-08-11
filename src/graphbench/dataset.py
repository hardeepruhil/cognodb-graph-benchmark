from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import csv
import gzip
import shutil
import urllib.request


SNAP_URL = "https://snap.stanford.edu/data/soc-Epinions1.txt.gz"
RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
RAW_GZ = RAW_DIR / "soc-Epinions1.txt.gz"
NODES_CSV = PROCESSED_DIR / "nodes.csv"
RELATIONSHIPS_CSV = PROCESSED_DIR / "relationships.csv"
START_NODES_TXT = PROCESSED_DIR / "start_nodes.txt"
METADATA_JSON = PROCESSED_DIR / "dataset_metadata.json"


@dataclass(frozen=True)
class DatasetPaths:
    nodes_csv: Path = NODES_CSV
    relationships_csv: Path = RELATIONSHIPS_CSV
    start_nodes_txt: Path = START_NODES_TXT
    metadata_json: Path = METADATA_JSON


def download_dataset(force: bool = False) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if RAW_GZ.exists() and not force:
        return RAW_GZ

    with urllib.request.urlopen(SNAP_URL, timeout=60) as response:
        with RAW_GZ.open("wb") as out:
            shutil.copyfileobj(response, out)
    return RAW_GZ


def iter_snap_edges(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            src, dst = line.split()
            if src != dst:
                yield int(src), int(dst)


def prepare_dataset(max_relationships: int = 150_000, force_download: bool = False) -> dict:
    raw_path = download_dataset(force=force_download)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    edges: list[tuple[int, int]] = []
    nodes: set[int] = set()
    seen: set[tuple[int, int]] = set()

    for src, dst in iter_snap_edges(raw_path):
        if (src, dst) in seen:
            continue
        seen.add((src, dst))
        edges.append((src, dst))
        nodes.add(src)
        nodes.add(dst)
        if len(edges) >= max_relationships:
            break

    with NODES_CSV.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id"])
        writer.writerows((node_id,) for node_id in sorted(nodes))

    with RELATIONSHIPS_CSV.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["src", "dst"])
        writer.writerows(edges)

    outgoing = {}
    for src, _ in edges:
        outgoing[src] = outgoing.get(src, 0) + 1

    start_nodes = [node for node, degree in sorted(outgoing.items()) if degree > 0]
    with START_NODES_TXT.open("w") as handle:
        handle.write("\n".join(str(node) for node in start_nodes))
        handle.write("\n")

    metadata = {
        "source": "SNAP soc-Epinions1",
        "source_page": "https://snap.stanford.edu/data/soc-Epinions1.html",
        "source_url": SNAP_URL,
        "published_nodes": 75879,
        "published_relationships": 508837,
        "nodes": len(nodes),
        "relationships": len(edges),
        "relationship_cap": max_relationships,
        "nodes_csv": str(NODES_CSV),
        "relationships_csv": str(RELATIONSHIPS_CSV),
        "start_nodes_txt": str(START_NODES_TXT),
    }

    import json

    METADATA_JSON.write_text(json.dumps(metadata, indent=2))
    return metadata


def load_start_nodes(path: Path = START_NODES_TXT) -> list[int]:
    return [int(line) for line in path.read_text().splitlines() if line.strip()]
