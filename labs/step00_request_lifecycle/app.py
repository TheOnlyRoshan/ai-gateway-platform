import sqlite3, time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()
db = sqlite3.connect("listings.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS listings (id INTEGER PRIMARY KEY, title TEXT, city TEXT, price INTEGER)")
db.executemany("INSERT OR IGNORE INTO listings VALUES (?,?,?,?)",
               [(1, "Lakeview cottage", "Coorg", 4500), (2, "Loft near MG Road", "Bengaluru", 3200)])
db.commit()
cache = {}

@app.get("/listings/{listing_id}")
def get_listing(listing_id: int):
    t0 = time.perf_counter()
    if listing_id in cache:
        source = "cache"
        row = cache[listing_id]
    else:
        time.sleep(0.02)   # simulate a DB on another machine (network + query), ~20 ms
        row = db.execute("SELECT id, title, city, price FROM listings WHERE id = ?", (listing_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="listing not found")
        cache[listing_id] = row
        source = "database"
    ms = round((time.perf_counter() - t0) * 1000, 3)
    return {"id": row[0], "title": row[1], "city": row[2], "price": row[3], "served_from": source, "server_ms": ms}

class PriceUpdate(BaseModel):
    price: int = Field(gt=0)

@app.put("/listings/{listing_id}")
def update_price(listing_id: int, body: PriceUpdate):
    cur = db.execute("UPDATE listings SET price = ? WHERE id = ?", (body.price, listing_id))
    db.commit()
    if cur.rowcount == 0:             # no row had that id
        raise HTTPException(status_code=404, detail="listing not found")
    cache.pop(listing_id, None)
    return {"id": listing_id, "price": body.price, "status": "updated"}