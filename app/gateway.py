from collections import defaultdict

from app.errors import ProviderTimeout, QuotaExceeded
from app.providers.base import Provider


class Gateway:
    """Talks to *a* provider through the Provider contract; never to a specific one."""

    def __init__(self, provider: Provider, token_quota: int | None = None):
        self.provider = provider              # handed in from outside (dependency injection)
        self.token_quota = token_quota        # max tokens per tenant; None = unlimited
        self.usage = defaultdict(int)         # tenant_id -> total tokens used

    def chat(self, tenant_id: str, prompt: str, model: str = "default") -> str:
        used = self.usage[tenant_id]
        if self.token_quota is not None and used >= self.token_quota:
            raise QuotaExceeded(f"tenant {tenant_id!r} used {used}/{self.token_quota} tokens")
        try:
            result = self.provider.complete(prompt, model)
        except TimeoutError as e:
            raise ProviderTimeout("the LLM provider did not respond in time") from e
        self.usage[tenant_id] += result.input_tokens + result.output_tokens
        return result.text