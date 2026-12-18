import os


# Helper function to replace decouple.config
def config(key, default=None, cast=None):
    """Get environment variable with optional type casting."""
    value = os.environ.get(key, default)
    if value is None:
        return default
    if cast is not None:
        if cast == bool:
            return str(value).lower() in ('true', '1', 'yes', 'on')
        return cast(value)
    return value


# Frontend URLs
FRONTEND_URL = config('FRONTEND_URL', default='http://localhost:3000')
# Backend URLs
BACKEND_DOMAIN = config('BACKEND_DOMAIN', default='http://api.prodvxcloud.io/')
