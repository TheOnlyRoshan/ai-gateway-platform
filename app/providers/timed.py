import time

from app.providers.base import Completion, Provider


class TimedProvider(Provider):
    """Wraps any provider and records how long each call takes. Same contract, extra behavior."""

    def __init__(self, inner: Provider):
        self.inner = inner
        self.name = f"timed({inner.name})"
        self.timings_ms: list[float] = []

    def complete(self, prompt: str, model: str, max_tokens: int = 256) -> Completion:
        start = time.perf_counter()
        try:
            return self.inner.complete(prompt, model, max_tokens)
        finally:
            self.timings_ms.append((time.perf_counter() - start) * 1000)