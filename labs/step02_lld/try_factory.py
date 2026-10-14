from app.gateway import Gateway
from app.providers.registry import create_provider

configs = [
    {"type": "mock"},
    {"type": "canned", "answer": "Configured, not hard-coded."},
]
for config in configs:
    gw = Gateway(create_provider(config))
    print(f"{config} ->", gw.chat("acme", "Who answers me?"))

try:
    create_provider({"type": "openai"})
except ValueError as e:
    print("error:", e)