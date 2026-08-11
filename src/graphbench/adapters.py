from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
import csv
import shutil
import time
from typing import Any

from .config import Platform


class Adapter(ABC):
    def __init__(self, platform: Platform):
        self.platform = platform

    @abstractmethod
    def close(self) -> None:
        ...

    @abstractmethod
    def clear(self) -> None:
        ...

    @abstractmethod
    def load(self, nodes_csv: Path, relationships_csv: Path, batch_size: int = 1000) -> dict[str, float]:
        ...

    @abstractmethod
    def query(self, workload: str, params: dict[str, Any]) -> Any:
        ...

    @abstractmethod
    def write_temp(self, src: int, dst: int, run_id: str) -> Any:
        ...

    def timed_query(self, workload: str, params: dict[str, Any]) -> tuple[Any, float]:
        started = time.perf_counter()
        value = self.query(workload, params)
        return value, (time.perf_counter() - started) * 1000


BOLT_QUERIES = {
    "point_lookup": "MATCH (p:Person {id: $id}) RETURN p.id LIMIT 1",
    "indexed_lookup": "MATCH (p:Person) WHERE p.id >= $lo AND p.id < $hi RETURN count(p)",
    "traverse_1hop": "MATCH (p:Person {id: $id})-[:TRUSTS]->(n) RETURN count(n)",
    "traverse_2hop": "MATCH (p:Person {id: $id})-[:TRUSTS*2]->(n) RETURN count(n)",
    "traverse_3hop": "MATCH (p:Person {id: $id})-[:TRUSTS*3]->(n) RETURN count(n)",
    "aggregation": "MATCH (p:Person)-[:TRUSTS]->() RETURN p.id, count(*) AS degree ORDER BY degree DESC LIMIT 20",
}


class BoltAdapter(Adapter):
    def __init__(self, platform: Platform):
        super().__init__(platform)
        from neo4j import GraphDatabase

        auth = (platform.user, platform.password) if platform.user else None
        self.driver = GraphDatabase.driver(platform.uri, auth=auth)

    def close(self) -> None:
        self.driver.close()

    def _execute(self, query: str, params: dict[str, Any] | None = None) -> Any:
        with self.driver.session() as session:
            result = session.run(query, params or {})
            return result.consume()

    def _try(self, query: str) -> None:
        try:
            self._execute(query)
        except Exception:
            pass

    def clear(self) -> None:
        self._execute("MATCH (n) DETACH DELETE n")

    def load(self, nodes_csv: Path, relationships_csv: Path, batch_size: int = 1000) -> dict[str, float]:
        self.clear()
        self._try("CREATE CONSTRAINT person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE")
        self._try("CREATE INDEX person_id IF NOT EXISTS FOR (p:Person) ON (p.id)")
        self._try("CREATE INDEX ON :Person(id)")

        started = time.perf_counter()
        node_count = 0
        rel_count = 0

        with nodes_csv.open(newline="") as handle:
            batch = []
            for row in csv.DictReader(handle):
                batch.append({"id": int(row["id"])})
                if len(batch) >= batch_size:
                    self._execute("UNWIND $rows AS row MERGE (:Person {id: row.id})", {"rows": batch})
                    node_count += len(batch)
                    batch = []
            if batch:
                self._execute("UNWIND $rows AS row MERGE (:Person {id: row.id})", {"rows": batch})
                node_count += len(batch)

        with relationships_csv.open(newline="") as handle:
            batch = []
            for row in csv.DictReader(handle):
                batch.append({"src": int(row["src"]), "dst": int(row["dst"])})
                if len(batch) >= batch_size:
                    self._execute(
                        "UNWIND $rows AS row "
                        "MATCH (a:Person {id: row.src}), (b:Person {id: row.dst}) "
                        "MERGE (a)-[:TRUSTS]->(b)",
                        {"rows": batch},
                    )
                    rel_count += len(batch)
                    batch = []
            if batch:
                self._execute(
                    "UNWIND $rows AS row "
                    "MATCH (a:Person {id: row.src}), (b:Person {id: row.dst}) "
                    "MERGE (a)-[:TRUSTS]->(b)",
                    {"rows": batch},
                )
                rel_count += len(batch)

        elapsed = time.perf_counter() - started
        return load_metrics(node_count, rel_count, elapsed)

    def query(self, workload: str, params: dict[str, Any]) -> Any:
        return self._execute(BOLT_QUERIES[workload], params)

    def write_temp(self, src: int, dst: int, run_id: str) -> Any:
        return self._execute(
            "MATCH (a:Person {id: $src}), (b:Person {id: $dst}) "
            "MERGE (a)-[:BENCH_TEMP {run_id: $run_id}]->(b)",
            {"src": src, "dst": dst, "run_id": run_id},
        )


class FalkorAdapter(Adapter):
    def __init__(self, platform: Platform):
        super().__init__(platform)
        import redis

        self.graph = platform.database or "epinions"
        self.client = redis.Redis.from_url(platform.uri, password=platform.password or None, decode_responses=True)

    def close(self) -> None:
        self.client.close()

    def _query(self, query: str) -> Any:
        return self.client.execute_command("GRAPH.QUERY", self.graph, query, "--compact")

    def clear(self) -> None:
        try:
            self.client.execute_command("GRAPH.DELETE", self.graph)
        except Exception:
            pass

    @staticmethod
    def _chunk_values(rows: list[dict[str, int]]) -> str:
        return "[" + ",".join("{" + ",".join(f"{key}:{value}" for key, value in row.items()) + "}" for row in rows) + "]"

    def load(self, nodes_csv: Path, relationships_csv: Path, batch_size: int = 500) -> dict[str, float]:
        self.clear()
        try:
            self._query("CREATE INDEX FOR (p:Person) ON (p.id)")
        except Exception:
            pass

        started = time.perf_counter()
        node_count = 0
        rel_count = 0

        with nodes_csv.open(newline="") as handle:
            batch = []
            for row in csv.DictReader(handle):
                batch.append({"id": int(row["id"])})
                if len(batch) >= batch_size:
                    self._query(f"UNWIND {self._chunk_values(batch)} AS row CREATE (:Person {{id: row.id}})")
                    node_count += len(batch)
                    batch = []
            if batch:
                self._query(f"UNWIND {self._chunk_values(batch)} AS row CREATE (:Person {{id: row.id}})")
                node_count += len(batch)

        with relationships_csv.open(newline="") as handle:
            batch = []
            for row in csv.DictReader(handle):
                batch.append({"src": int(row["src"]), "dst": int(row["dst"])})
                if len(batch) >= batch_size:
                    self._load_falkor_rels(batch)
                    rel_count += len(batch)
                    batch = []
            if batch:
                self._load_falkor_rels(batch)
                rel_count += len(batch)

        return load_metrics(node_count, rel_count, time.perf_counter() - started)

    def _load_falkor_rels(self, rows: list[dict[str, int]]) -> None:
        self._query(
            f"UNWIND {self._chunk_values(rows)} AS row "
            "MATCH (a:Person {id: row.src}), (b:Person {id: row.dst}) "
            "CREATE (a)-[:TRUSTS]->(b)"
        )

    def query(self, workload: str, params: dict[str, Any]) -> Any:
        safe = {key: int(value) for key, value in params.items() if key in {"id", "lo", "hi"}}
        queries = {
            "point_lookup": f"MATCH (p:Person {{id: {safe['id']}}}) RETURN p.id LIMIT 1",
            "indexed_lookup": f"MATCH (p:Person) WHERE p.id >= {safe['lo']} AND p.id < {safe['hi']} RETURN count(p)",
            "traverse_1hop": f"MATCH (p:Person {{id: {safe['id']}}})-[:TRUSTS]->(n) RETURN count(n)",
            "traverse_2hop": f"MATCH (p:Person {{id: {safe['id']}}})-[:TRUSTS*2]->(n) RETURN count(n)",
            "traverse_3hop": f"MATCH (p:Person {{id: {safe['id']}}})-[:TRUSTS*3]->(n) RETURN count(n)",
            "aggregation": "MATCH (p:Person)-[:TRUSTS]->() RETURN p.id, count(*) AS degree ORDER BY degree DESC LIMIT 20",
        }
        return self._query(queries[workload])

    def write_temp(self, src: int, dst: int, run_id: str) -> Any:
        return self._query(
            f"MATCH (a:Person {{id: {int(src)}}}), (b:Person {{id: {int(dst)}}}) "
            f"CREATE (a)-[:BENCH_TEMP {{run_id: '{run_id}'}}]->(b)"
        )


class KuzuAdapter(Adapter):
    def __init__(self, platform: Platform):
        super().__init__(platform)
        import kuzu

        self.path = Path(platform.uri)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = kuzu.Database(str(self.path))
        self.conn = kuzu.Connection(self.db)

    def close(self) -> None:
        self.conn.close()

    def clear(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass
        if self.path.is_dir():
            shutil.rmtree(self.path)
        elif self.path.exists():
            self.path.unlink()
        import kuzu

        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = kuzu.Database(str(self.path))
        self.conn = kuzu.Connection(self.db)

    def _execute(self, query: str) -> Any:
        return self.conn.execute(query)

    def load(self, nodes_csv: Path, relationships_csv: Path, batch_size: int = 1000) -> dict[str, float]:
        del batch_size
        self.clear()
        started = time.perf_counter()
        self._execute("CREATE NODE TABLE Person(id INT64, PRIMARY KEY(id))")
        self._execute("CREATE REL TABLE TRUSTS(FROM Person TO Person)")
        self._execute(f'COPY Person FROM "{nodes_csv.resolve()}" (HEADER=true)')
        self._execute(f'COPY TRUSTS FROM "{relationships_csv.resolve()}" (HEADER=true)')
        node_count = count_csv_rows(nodes_csv)
        rel_count = count_csv_rows(relationships_csv)
        return load_metrics(node_count, rel_count, time.perf_counter() - started)

    def query(self, workload: str, params: dict[str, Any]) -> Any:
        node_id = int(params.get("id", 0))
        lo = int(params.get("lo", 0))
        hi = int(params.get("hi", lo + 100))
        queries = {
            "point_lookup": f"MATCH (p:Person {{id: {node_id}}}) RETURN p.id LIMIT 1",
            "indexed_lookup": f"MATCH (p:Person) WHERE p.id >= {lo} AND p.id < {hi} RETURN count(p)",
            "traverse_1hop": f"MATCH (p:Person {{id: {node_id}}})-[:TRUSTS]->(n) RETURN count(n)",
            "traverse_2hop": f"MATCH (p:Person {{id: {node_id}}})-[:TRUSTS]->()-[:TRUSTS]->(n) RETURN count(n)",
            "traverse_3hop": f"MATCH (p:Person {{id: {node_id}}})-[:TRUSTS]->()-[:TRUSTS]->()-[:TRUSTS]->(n) RETURN count(n)",
            "aggregation": "MATCH (p:Person)-[:TRUSTS]->() RETURN p.id, count(*) AS degree ORDER BY degree DESC LIMIT 20",
        }
        return self._execute(queries[workload])

    def write_temp(self, src: int, dst: int, run_id: str) -> Any:
        del run_id
        return self._execute(
            f"MATCH (a:Person {{id: {int(src)}}}), (b:Person {{id: {int(dst)}}}) "
            "CREATE (a)-[:TRUSTS]->(b)"
        )


def adapter_for(platform: Platform) -> Adapter:
    if platform.kind == "bolt":
        return BoltAdapter(platform)
    if platform.kind == "falkordb":
        return FalkorAdapter(platform)
    if platform.kind == "kuzu":
        return KuzuAdapter(platform)
    raise ValueError(f"Unsupported platform kind: {platform.kind}")


def count_csv_rows(path: Path) -> int:
    with path.open(newline="") as handle:
        return max(0, sum(1 for _ in handle) - 1)


def load_metrics(node_count: int, rel_count: int, elapsed: float) -> dict[str, float]:
    return {
        "nodes": node_count,
        "relationships": rel_count,
        "load_time_s": elapsed,
        "nodes_per_s": node_count / elapsed if elapsed else 0.0,
        "relationships_per_s": rel_count / elapsed if elapsed else 0.0,
    }
