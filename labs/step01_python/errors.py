class GatewayError(Exception):
    status_code = 500

class RateLimitExceeded(GatewayError):
    status_code = 429

class ProviderTimeout(GatewayError):
    status_code = 504