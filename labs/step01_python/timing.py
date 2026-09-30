import time
from contextlib import contextmanager

@contextmanager
def timed(label: str):
    start = time.perf_counter()
    print(f"[{label}] start")
    try:
        yield
    finally:
        ms = (time.perf_counter() - start) * 1000
        print(f"[{label}] finished in {ms:.1f} ms")

with timed("provider call"):
    time.sleep(0.05)                      # pretend to call an LLM provider

try:
    with timed("failing call"):
        time.sleep(0.02)
        raise TimeoutError("provider timed out")
except TimeoutError as e:
    print("caught:", e)