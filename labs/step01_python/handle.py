from errors import GatewayError, RateLimitExceeded, ProviderTimeout

def call_provider(tenant: str, used: int, limit: int, provider_up: bool = True) -> str:
    if used >= limit:
        raise RateLimitExceeded(f"{tenant} used {used}/{limit} requests")
    if not provider_up:
        raise ProviderTimeout("provider did not answer within 30s")
    return "ok"

for args in [("acme", 3, 10), ("acme", 10, 10), ("beta", 1, 10, False)]:
    try:
        print("result:", call_provider(*args))
    except GatewayError as e:
        print(f"{type(e).__name__} -> HTTP {e.status_code}: {e}")