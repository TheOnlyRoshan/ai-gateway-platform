from app.gateway import Gateway
from app.providers.canned import CannedProvider
from app.providers.mock import MockProvider

for provider in [MockProvider(), CannedProvider("Gateways route LLM traffic.")]:
    gw = Gateway(provider)
    print(f"[{provider.name}]", gw.chat("acme", "What is a gateway?"))
    gw.chat("acme", "Second question here")
    gw.chat("beta", "Hi")
    print(f"[{provider.name}] usage:", dict(gw.usage))