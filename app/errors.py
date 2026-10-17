class GatewayError(Exception):
    """Base class for every failure the gateway reports to callers."""
    status_code = 500
    error_type = "internal_error"


class QuotaExceeded(GatewayError):
    status_code = 429
    error_type = "quota_exceeded"


class ProviderTimeout(GatewayError):
    status_code = 504
    error_type = "provider_timeout"

class IdempotencyConflict(GatewayError):
    status_code = 409
    error_type = "idempotency_conflict"