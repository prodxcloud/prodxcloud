import os
from .base import FRONTEND_URL, BACKEND_DOMAIN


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


# Stripe Configuration
STRIPE_SECRET_KEY = config('STRIPE_SECRET_KEY', default=os.environ.get("STRIPE_SECRET_KEY"))
STRIPE_PUBLISHABLE_KEY = config('STRIPE_PUBLISHABLE_KEY', default=os.environ.get("STRIPE_PUBLISHABLE_KEY"))
STRIPE_WEBHOOK_SECRET = config('STRIPE_WEBHOOK_SECRET', default=os.environ.get("STRIPE_WEBHOOK_SECRET"))

# Frontend URLs
STRIPE_SUCCESS_URL = config('STRIPE_SUCCESS_URL', default=FRONTEND_URL + '/checkout/success')
STRIPE_CANCEL_URL = config('STRIPE_CANCEL_URL', default=FRONTEND_URL + '/checkout/cancel')

# Backend URLs
PAYMENT_SUCCESS_URL = config('PAYMENT_SUCCESS_URL', default=BACKEND_DOMAIN + 'api/v1/products/success/')
PAYMENT_CANCEL_URL = config('PAYMENT_CANCEL_URL', default=BACKEND_DOMAIN + 'api/v1/products/cancel/')
