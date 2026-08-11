from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Platform:
    key: str
    name: str
    kind: str
    uri: str = ""
    user: str = ""
    password: str = ""
    database: str = ""
    enabled: bool = True


def configured_platforms() -> dict[str, Platform]:
    platforms: dict[str, Platform] = {}

    cognodb_uri = os.getenv("COGNODB_URI", "")
    cognodb_password = os.getenv("COGNODB_PASSWORD", "")
    if cognodb_uri and cognodb_password and "your-instance-id" not in cognodb_uri:
        platforms["cognodb"] = Platform(
            key="cognodb",
            name="CognoDB Cloud",
            kind="bolt",
            uri=cognodb_uri,
            user=os.getenv("COGNODB_USER", "cognodb"),
            password=cognodb_password,
        )

    if os.getenv("NEO4J_URI") and os.getenv("NEO4J_PASSWORD"):
        platforms["neo4j"] = Platform(
            key="neo4j",
            name="Neo4j",
            kind="bolt",
            uri=os.environ["NEO4J_URI"],
            user=os.getenv("NEO4J_USER", "neo4j"),
            password=os.environ["NEO4J_PASSWORD"],
        )

    if os.getenv("MEMGRAPH_URI"):
        platforms["memgraph"] = Platform(
            key="memgraph",
            name="Memgraph",
            kind="bolt",
            uri=os.environ["MEMGRAPH_URI"],
            user=os.getenv("MEMGRAPH_USER", ""),
            password=os.getenv("MEMGRAPH_PASSWORD", ""),
        )

    if os.getenv("FALKORDB_HOST"):
        host = os.environ["FALKORDB_HOST"]
        port = os.getenv("FALKORDB_PORT", "6379")
        platforms["falkordb"] = Platform(
            key="falkordb",
            name="FalkorDB",
            kind="falkordb",
            uri=f"redis://{host}:{port}",
            database=os.getenv("FALKORDB_GRAPH", "epinions"),
            password=os.getenv("FALKORDB_PASSWORD", ""),
        )

    kuzu_path = os.getenv("KUZU_PATH", "kuzu_db/epinions")
    platforms["kuzu"] = Platform(
        key="kuzu",
        name="Kuzu",
        kind="kuzu",
        uri=str(Path(kuzu_path)),
    )

    return platforms


def select_platforms(keys: list[str] | None) -> list[Platform]:
    platforms = configured_platforms()
    if not keys:
        return list(platforms.values())

    missing = [key for key in keys if key not in platforms]
    if missing:
        known = ", ".join(sorted(platforms))
        raise SystemExit(f"Unknown or unconfigured database(s): {', '.join(missing)}. Known: {known}")
    return [platforms[key] for key in keys]
