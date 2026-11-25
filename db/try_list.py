from app.storage import PostgresUsageStore

store = PostgresUsageStore("dbname=gateway")
for prompt in ["What is a gateway?", "And a second question?", "Third one here?"]:
    store.record("acme", prompt, 9)
store.record("beta", "Hi", 3)

print("page 1:", store.list_requests("acme", after_id=0, limit=2))
print("page 2:", store.list_requests("acme", after_id=2, limit=2))
print("delta: ", store.list_requests("delta", after_id=0, limit=2))