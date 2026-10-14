from app.providers.base import Completion, Provider


class MockProvider(Provider):
    """A fake provider for local development and tests: no network, no cost."""
    name = "mock"

    def complete(self, prompt: str, model: str, max_tokens: int = 256) -> Completion:
        words = f"echo: {prompt}".split()[:max_tokens]
        return Completion(
            text=" ".join(words),
            model=model,
            input_tokens=len(prompt.split()),
            output_tokens=len(words),
        )