import pytest

from app.gateway import Gateway
from app.providers.base import Completion, Provider
from app.providers.canned import CannedProvider
from app.providers.timed import TimedProvider


@pytest.fixture
def gateway():
    """A fresh Gateway with a predictable provider, rebuilt for every test."""
    return Gateway(CannedProvider("two words"))


def test_chat_returns_provider_text(gateway):
    assert gateway.chat("acme", "hello") == "two words"


def test_usage_adds_input_and_output_tokens(gateway):
    gateway.chat("acme", "one two three")        # 3 in + 2 out
    gateway.chat("acme", "four")                 # 1 in + 2 out
    assert gateway.store.tokens_used("acme") == 8
    #assert gateway.usage["acme"] == 8


def test_usage_is_tracked_per_tenant(gateway):
    gateway.chat("acme", "hi")
    gateway.chat("beta", "hi there")
    #assert dict(gateway.usage) == {"acme": 3, "beta": 4}
    assert gateway.store.tokens_used("acme") == 3
    assert gateway.store.tokens_used("beta") == 4


class FailingProvider(Provider):
    """A stand-in for a provider that is down."""
    name = "failing"

    def complete(self, prompt, model, max_tokens=256) -> Completion:
        raise TimeoutError("provider timed out")


def test_timed_provider_records_time_even_when_call_fails():
    timed = TimedProvider(FailingProvider())
    with pytest.raises(TimeoutError):
        timed.complete("hi", model="m")
    assert len(timed.timings_ms) == 1