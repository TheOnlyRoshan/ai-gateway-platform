from dataclasses import dataclass
from pydantic import BaseModel, ValidationError

@dataclass
class ChatRequestDC:
    tenant_id: str
    max_tokens: int = 256

class ChatRequest(BaseModel):
    tenant_id: str
    max_tokens: int = 256

print("dataclass:", ChatRequestDC(tenant_id="acme", max_tokens="lots"))
print("pydantic, '512':", ChatRequest(tenant_id="acme", max_tokens="512"))
try:
    ChatRequest(tenant_id="acme", max_tokens="lots")
except ValidationError as e:
    print("pydantic, 'lots':", e.errors()[0]["msg"])