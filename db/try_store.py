# db/try_store.py
from app.storage import PostgresUsageStore

store = PostgresUsageStore("dbname=gateway")
store.record("acme", "What is a gateway?", 9)          # call 1 for acme, 9 tokens
store.record("acme", "And a second question?", 9)      # call 2 for acme, 9 tokens
print("acme:", store.tokens_used("acme"), "| delta:", store.tokens_used("delta"))