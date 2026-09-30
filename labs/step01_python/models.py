from dataclasses import dataclass, field

# as a dict: a typo goes unnoticed
req = {"tenant_id": "acme", "model": "gpt-small", "mesages": ["hi"]}   # typo: mesages
print("dict:", req.get("messages"))

# as a dataclass: the same typo is caught immediately
@dataclass
class ChatRequest:
    tenant_id: str
    model: str
    messages: list[str] = field(default_factory=list)
    max_tokens: int = 256

ok = ChatRequest(tenant_id="acme", model="gpt-small", messages=["hi"])
print("dataclass:", ok)
print("field access:", ok.max_tokens)
try:
    ChatRequest(tenant_id="acme", model="gpt-small", mesages=["hi"])
except TypeError as e:
    print("typo caught:", e)