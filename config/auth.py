import os

# =============================================================================
# OAUTH CONFIGURATION - Social Login Providers
# =============================================================================

# Backend and Frontend URLs for OAuth redirects
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://localhost:8742')
FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:3000')

# Allowed redirect targets after OAuth login (whitelist for security)
OAUTH_ALLOWED_REDIRECTS = [
    '/dashboard',
    '/dashboard/',
    '/settings',
    '/settings/',
    '/pages/settings',
    '/pages/settings/',
    '/profile',
    '/profile/',
    '/',
]

# =============================================================================
# Google OAuth2 Configuration (OIDC)
# =============================================================================
# Scopes: openid email profile. Credentials must only come from the runtime
# environment/vault; never keep client secrets or production IDs in source.
GOOGLE_CLIENT_ID = (
    os.environ.get('GOOGLE_CLIENT_ID')
    or os.environ.get('GOOGLE_OAUTH2_CLIENT_ID', '')
)
GOOGLE_CLIENT_SECRET = (
    os.environ.get('GOOGLE_CLIENT_SECRET')
    or os.environ.get('GOOGLE_OAUTH2_CLIENT_SECRET', '')
)

# Backward compatibility aliases (some parts of the codebase still reference these names)
GOOGLE_OAUTH2_CLIENT_ID = GOOGLE_CLIENT_ID
GOOGLE_OAUTH2_CLIENT_SECRET = GOOGLE_CLIENT_SECRET

# Google OAuth endpoints
GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v3/userinfo'
GOOGLE_SCOPES = ['openid', 'email', 'profile']

# =============================================================================
# GitHub OAuth2 Configuration
# =============================================================================
# Scopes: read:user user:email
GITHUB_CLIENT_ID = os.environ.get('GITHUB_CLIENT_ID', '')
GITHUB_CLIENT_SECRET = os.environ.get('GITHUB_CLIENT_SECRET', '')

# GitHub OAuth endpoints
GITHUB_AUTH_URL = 'https://github.com/login/oauth/authorize'
GITHUB_TOKEN_URL = 'https://github.com/login/oauth/access_token'
GITHUB_USERINFO_URL = 'https://api.github.com/user'
GITHUB_USER_EMAILS_URL = 'https://api.github.com/user/emails'
GITHUB_SCOPES = ['read:user', 'user:email']

# =============================================================================
# Microsoft Entra ID (Azure AD) OAuth2 Configuration
# =============================================================================
# Scopes: openid profile email
MICROSOFT_CLIENT_ID = os.environ.get('MICROSOFT_CLIENT_ID', '')
MICROSOFT_CLIENT_SECRET = os.environ.get('MICROSOFT_CLIENT_SECRET', '')
MICROSOFT_TENANT_ID = os.environ.get(
    'MICROSOFT_TENANT_ID',
    'common'  # Use 'common' for multi-tenant or specific tenant ID
)

# Microsoft OAuth endpoints (using common tenant for multi-tenant support)
MICROSOFT_AUTH_URL = f'https://login.microsoftonline.com/{MICROSOFT_TENANT_ID}/oauth2/v2.0/authorize'
MICROSOFT_TOKEN_URL = f'https://login.microsoftonline.com/{MICROSOFT_TENANT_ID}/oauth2/v2.0/token'
MICROSOFT_USERINFO_URL = 'https://graph.microsoft.com/v1.0/me'
# User.Read scope is required to access Microsoft Graph /me endpoint
MICROSOFT_SCOPES = ['openid', 'profile', 'email', 'User.Read']

# =============================================================================
# OAuth Provider Configuration Map
# =============================================================================
OAUTH_PROVIDERS = {
    'google': {
        'client_id': GOOGLE_CLIENT_ID,
        'client_secret': GOOGLE_CLIENT_SECRET,
        'auth_url': GOOGLE_AUTH_URL,
        'token_url': GOOGLE_TOKEN_URL,
        'userinfo_url': GOOGLE_USERINFO_URL,
        'scopes': GOOGLE_SCOPES,
        'callback_path': '/api/v1/auth/oauth/callback/google/',
    },
    'github': {
        'client_id': GITHUB_CLIENT_ID,
        'client_secret': GITHUB_CLIENT_SECRET,
        'auth_url': GITHUB_AUTH_URL,
        'token_url': GITHUB_TOKEN_URL,
        'userinfo_url': GITHUB_USERINFO_URL,
        'scopes': GITHUB_SCOPES,
        'callback_path': '/api/v1/auth/oauth/callback/github/',
    },
    'microsoft': {
        'client_id': MICROSOFT_CLIENT_ID,
        'client_secret': MICROSOFT_CLIENT_SECRET,
        'auth_url': MICROSOFT_AUTH_URL,
        'token_url': MICROSOFT_TOKEN_URL,
        'userinfo_url': MICROSOFT_USERINFO_URL,
        'scopes': MICROSOFT_SCOPES,
        'callback_path': '/api/v1/auth/oauth/callback/microsoft/',
    },
}
