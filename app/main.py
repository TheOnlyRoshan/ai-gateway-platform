from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from fastapi import Depends, FastAPI, Header, Request
from app.errors import GatewayError, IdempotencyConflict
from app.gateway import Gateway
from app.providers.registry import create_provider

app = FastAPI(title="AI Gateway Platform")
_gateway = Gateway(create_provider({"type": "mock"}), token_quota=30)   # tiny quota so you can hit it


def get_gateway() -> Gateway:
    """FastAPI calls this to hand each request its Gateway. Tests replace it with their own."""
    return _gateway

# (tenant_id, idempotency key) -> (request fingerprint, saved response). In memory for now; Redis in Step 9.
_idempotency_store: dict[tuple[str, str], tuple[str, dict]] = {}

@app.exception_handler(GatewayError)
def handle_gateway_error(request: Request, exc: GatewayError) -> JSONResponse:
    """Turn any GatewayError into an HTTP response with the right status and a consistent body."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"type": exc.error_type, "message": str(exc)}},
    )


class ChatRequest(BaseModel):
    tenant_id: str
    prompt: str = Field(min_length=1)
    model: str = "default"


class ChatResponse(BaseModel):
    text: str
    tenant_id: str
    tokens_used_total: int


@app.post("/v1/chat/completions", response_model=ChatResponse)
def chat_completions(
    body: ChatRequest,
    gateway: Gateway = Depends(get_gateway),
    idempotency_key: str | None = Header(default=None),
) -> ChatResponse:
    if idempotency_key:
        store_key = (body.tenant_id, idempotency_key)
        fingerprint = body.model_dump_json()
        if store_key in _idempotency_store:
            saved_fingerprint, saved_response = _idempotency_store[store_key]
            if saved_fingerprint != fingerprint:
                raise IdempotencyConflict("this Idempotency-Key was already used with a different request")
            return ChatResponse(**saved_response)            # replay: no provider call, no new usage

    text = gateway.chat(body.tenant_id, body.prompt, body.model)
    response = ChatResponse(text=text, tenant_id=body.tenant_id,
                            tokens_used_total=gateway.usage[body.tenant_id])
    if idempotency_key:
        _idempotency_store[store_key] = (fingerprint, response.model_dump())
    return response