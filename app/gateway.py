from collections import defaultdict

from app.providers.base import Provider


class Gateway:
    """Talks to *a* provider through the Provider contract; never to a specific one."""

    def __init__(self, provider: Provider):
        self.provider = provider              # handed in from outside (dependency injection)
        self.usage = defaultdict(int)         # tenant_id -> total tokens used

    def chat(self, tenant_id: str, prompt: str, model: str = "default") -> str:
        result = self.provider.complete(prompt, model)
        self.usage[tenant_id] += result.input_tokens + result.output_tokens
        return result.text