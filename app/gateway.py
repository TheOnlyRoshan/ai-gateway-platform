from collections import defaultdict

from app.errors import ProviderTimeout, QuotaExceeded
from app.providers.base import Provider


class Gateway:
    """Talks to *a* provider through the Provider contract; never to a specific one."""

    def __init__(self, provider: Provider, token_quota: int | None = None):
        self.provider = provider              # handed in from outside (dependency injection)
        self.token_quota = token_quota        # max tokens per tenant; None = unlimited
        self.usage = defaultdict(int)         # tenant_id -> total tokens used
        self.request_log: list[dict] = []      # every successful call, oldest first
        self._next_id = 1

    def chat(self, tenant_id: str, prompt: str, model: str = "default") -> str:
        used = self.usage[tenant_id]
        if self.token_quota is not None and used >= self.token_quota:
            raise QuotaExceeded(f"tenant {tenant_id!r} used {used}/{self.token_quota} tokens")
        try:
            result = self.provider.complete(prompt, model)
        except TimeoutError as e:
            raise ProviderTimeout("the LLM provider did not respond in time") from e
        tokens = result.input_tokens + result.output_tokens
        self.usage[tenant_id] += tokens
        self.request_log.append({"id": self._next_id, "tenant_id": tenant_id,
                                 "prompt": prompt, "tokens": tokens})
        self._next_id += 1
        return result.text