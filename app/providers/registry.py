from app.providers.base import Provider
from app.providers.canned import CannedProvider
from app.providers.mock import MockProvider

# provider type name -> class that implements it
PROVIDERS: dict[str, type[Provider]] = {
    "mock": MockProvider,
    "canned": CannedProvider,
}


def create_provider(config: dict) -> Provider:
    """Build a provider from configuration, e.g. {"type": "canned", "answer": "hi"}."""
    kind = config.get("type")
    cls = PROVIDERS.get(kind)
    if cls is None:
        raise ValueError(f"unknown provider type {kind!r}; known types: {sorted(PROVIDERS)}")
    options = {key: value for key, value in config.items() if key != "type"}
    return cls(**options)