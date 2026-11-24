import psycopg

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