from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.errors import GatewayError
from app.gateway import Gateway
from app.providers.registry import create_provider

app = FastAPI(title="AI Gateway Platform")
_gateway = Gateway(create_provider({"type": "mock"}), token_quota=30)   # tiny quota so you can hit it


def get_gateway() -> Gateway:
    """FastAPI calls this to hand each request its Gateway. Tests replace it with their own."""
    return _gateway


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
def chat_completions(body: ChatRequest, gateway: Gateway = Depends(get_gateway)) -> ChatResponse:
    text = gateway.chat(body.tenant_id, body.prompt, body.model)
    return ChatResponse(text=text, tenant_id=body.tenant_id,
                        tokens_used_total=gateway.usage[body.tenant_id])