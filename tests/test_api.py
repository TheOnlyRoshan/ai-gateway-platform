import pytest
from fastapi.testclient import TestClient

from app.gateway import Gateway
from app.main import app, get_gateway
from app.providers.base import Completion, Provider
from app.providers.canned import CannedProvider

URL = "/v1/chat/completions"


class FailingProvider(Provider):
    name = "failing"

    def complete(self, prompt, model, max_tokens=256) -> Completion:
        raise TimeoutError("provider timed out")


def client_with(gateway: Gateway) -> TestClient:
    """A test client whose requests use the given Gateway instead of the real one."""
    app.dependency_overrides[get_gateway] = lambda: gateway
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_overrides():
    yield
    app.dependency_overrides.clear()


def test_chat_returns_200_and_text():
    client = client_with(Gateway(CannedProvider("ok")))
    r = client.post(URL, json={"tenant_id": "acme", "prompt": "hi"})
    assert r.status_code == 200
    assert r.json() == {"text": "ok", "tenant_id": "acme", "tokens_used_total": 2}


def test_empty_prompt_is_rejected_with_422():
    client = client_with(Gateway(CannedProvider("ok")))
    r = client.post(URL, json={"tenant_id": "acme", "prompt": ""})
    assert r.status_code == 422


def test_get_is_not_allowed():
    client = client_with(Gateway(CannedProvider("ok")))
    assert client.get(URL).status_code == 405


def test_quota_exceeded_returns_429_with_error_body():
    client = client_with(Gateway(CannedProvider("ok"), token_quota=2))
    client.post(URL, json={"tenant_id": "acme", "prompt": "hi"})        # uses 2 tokens
    r = client.post(URL, json={"tenant_id": "acme", "prompt": "hi"})
    assert r.status_code == 429
    assert r.json()["error"]["type"] == "quota_exceeded"


def test_provider_timeout_returns_504():
    client = client_with(Gateway(FailingProvider()))
    r = client.post(URL, json={"tenant_id": "acme", "prompt": "hi"})
    assert r.status_code == 504
    assert r.json()["error"]["type"] == "provider_timeout"