from app.errors import ProviderTimeout, QuotaExceeded
from app.providers.base import Provider
from app.storage import MemoryUsageStore


class Gateway:
    """Talks to *a* provider through the Provider contract; never to a specific one."""

    def __init__(self, provider: Provider, token_quota: int | None = None, store=None):
        self.provider = provider              # handed in from outside (dependency injection)
        self.token_quota = token_quota        # max tokens per tenant; None = unlimited
        self.store = store if store is not None else MemoryUsageStore()   # where usage lives

    def chat(self, tenant_id: str, prompt: str, model: str = "default") -> str:
        used = self.store.tokens_used(tenant_id)                 # READ: quota check
        if self.token_quota is not None and used >= self.token_quota:
            raise QuotaExceeded(f"tenant {tenant_id!r} used {used}/{self.token_quota} tokens")
        try:
            result = self.provider.complete(prompt, model)
        except TimeoutError as e:
            raise ProviderTimeout("the LLM provider did not respond in time") from e
        tokens = result.input_tokens + result.output_tokens
        self.store.record(tenant_id, prompt, tokens)             # WRITE: one row per call
        return result.text