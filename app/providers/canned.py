from app.providers.base import Completion, Provider


class CannedProvider(Provider):
    """Always returns the same answer. Useful as a stub in tests."""
    name = "canned"

    def __init__(self, answer: str):
        self.answer = answer

    def complete(self, prompt: str, model: str, max_tokens: int = 256) -> Completion:
        return Completion(
            text=self.answer,
            model=model,
            input_tokens=len(prompt.split()),
            output_tokens=len(self.answer.split()),
        )