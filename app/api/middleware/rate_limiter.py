"""Rate limiting middleware using slowapi."""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.config import get_settings

settings = get_settings()

# Initialize limiter
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.api_rate_limit])
