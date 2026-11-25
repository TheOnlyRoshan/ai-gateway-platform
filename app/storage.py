from collections import defaultdict

import psycopg


class MemoryUsageStore:
    """The usage ledger kept in Python memory: fast, but lost on restart. Used by the tests."""

    def __init__(self):
        self.usage = defaultdict(int)          # tenant_id -> total tokens used
        self.rows: list[dict] = []             # every successful call, oldest first
        self._next_id = 1

    def record(self, tenant_id: str, prompt: str, tokens: int) -> None:
        self.usage[tenant_id] += tokens
        self.rows.append({"id": self._next_id, "tenant_id": tenant_id, "prompt": prompt, "tokens": tokens})
        self._next_id += 1

    def tokens_used(self, tenant_id: str) -> int:
        return self.usage[tenant_id]

    def list_requests(self, tenant_id: str, after_id: int, limit: int) -> list[dict]:
        return [r for r in self.rows if r["tenant_id"] == tenant_id and r["id"] > after_id][:limit]


class PostgresUsageStore:
    """The gateway's usage ledger, kept in the gateway_requests table."""

    def __init__(self, conninfo: str):
        self.conninfo = conninfo          # e.g. "dbname=gateway"; saved for the methods below

    def record(self, tenant_id: str, prompt: str, tokens: int) -> None:
        """Write one row: one successful gateway call."""
        with psycopg.connect(self.conninfo) as conn:      # commits when the block ends
            conn.execute(
                "INSERT INTO gateway_requests (tenant_id, prompt, tokens) VALUES (%s, %s, %s)",
                (tenant_id, prompt, tokens),
            )

    def tokens_used(self, tenant_id: str) -> int:
        """Total tokens this tenant has used; 0 if it has no rows."""
        with psycopg.connect(self.conninfo) as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(tokens), 0) FROM gateway_requests WHERE tenant_id = %s",
                (tenant_id,),
            ).fetchone()
        return row[0]

    def list_requests(self, tenant_id: str, after_id: int, limit: int) -> list[dict]:
        """One page of this tenant's calls: ids after after_id, oldest first, at most limit."""
        with psycopg.connect(self.conninfo) as conn:
            rows = conn.execute(
                "SELECT id, prompt, tokens FROM gateway_requests"
                " WHERE tenant_id = %s AND id > %s ORDER BY id LIMIT %s",
                (tenant_id, after_id, limit),
            ).fetchall()
        return [{"id": r[0], "prompt": r[1], "tokens": r[2]} for r in rows]