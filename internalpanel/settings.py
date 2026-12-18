"""
vxcloud Multi-tenant SaaS Platform
====================================

Copyright (c) 2025 app-domain.com
All rights reserved.

This source code is licensed under the terms of the MIT license.
See LICENSE file in the project root for details.

Django settings for internalpanel project.
For more information on this file, see
https://docs.djangoproject.com/en/5.0/topics/settings/
"""
import os
import socket
from datetime import timedelta
from pathlib import Path
from unipath import Path
from dotenv import load_dotenv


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
from config.base import *
from config.payment import *
from config.aws import *
from config.frontend import *
from config.auth import *

# Load environment variables from .env file
load_dotenv()

#######################
# PATH CONFIGURATION
#######################

# Build paths inside the project
BASE_DIR = Path(__file__).resolve().parent.parent
CORE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Ensure logs directory exists
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOGS_DIR, exist_ok=True)

#######################
# CORE CONFIGURATION
#######################

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default=os.environ.get("DJANGO_SECRET_KEY"))

# Site ID (required for django.contrib.sites)
SITE_ID = 1

# Append slash to URLs
APPEND_SLASH = False

# Root URL Configuration
ROOT_URLCONF = 'internalpanel.urls'

# WSGI Application
WSGI_APPLICATION = 'internalpanel.wsgi.application'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

#######################
# HOST CONFIGURATION
#######################

ALLOWED_HOSTS = ['*']

#######################
# CORS CONFIGURATION
#######################

CORS_ALLOW_ALL_ORIGINS = True if DEBUG else False
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # React development server
    "http://localhost:8000",  # Django development server
    "http://localhost:8080",  # Django development server
    "http://localhost:8742",  # Production server
    "http://localhost:8744",  # Go service
    "https://cloud.vxcloud.io",  # Go service
    "https://django.vxcloud.io",
    "https://api.vxcloud.io",
    "https://salesshift.vxcloud.io",
    "https://vxadmin.vxcloud.io",
    "https://webmail.vxcloud.io",
    "https://qa.vxcloud.io",
    "http://127.0.0.1:8744",  # Go service (alternative)
    "http://127.0.0.1:8000",  # (alternative)
    "http://127.0.0.1:4005",  # (alternative)
    "http://127.0.0.1:4006",  # (alternative)
    "http://127.0.0.1:4007",  # (alternative)
    "http://127.0.0.1:4008",  # (alternative)
    "http://127.0.0.1:4009",  # (alternative)
    "http://127.0.0.1:4010",  # (alternative)
    "http://127.0.0.1:4011",  # (alternative)
    "http://127.0.0.1:4012",  # (alternative)
]

CORS_ALLOW_METHODS = [
    'DELETE',
    'GET',
    'OPTIONS',
    'PATCH',
    'POST',
    'PUT',
]

CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'Access-Control-Allow-Origin',
    'Access-Control-Allow-Headers',
    'Access-Control-Allow-Methods',
]

# CSRF trusted origins: include local frontend dev origins & vxcloud domains so Django's
# CSRF origin check doesn't reject requests coming from Cloudflare Tunnels or frontend apps.
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://django.vxcloud.io",
    "http://django.vxcloud.io",
    "https://*.vxcloud.io",
    "http://*.vxcloud.io",
]

#######################
# MIDDLEWARE CONFIGURATION
#######################

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'allauth.account.middleware.AccountMiddleware',
]

ROOT_URLCONF = 'internalpanel.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'internalpanel.wsgi.application'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField" 

#######################
# DATABASE CONFIGURATION
#######################

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('POSTGRES_DB', default='vacloudopsdb1'),
        'USER': config('POSTGRES_USER', default='postgres'),
        'PASSWORD': config('POSTGRES_PASSWORD', default='postgres'),
        'HOST': config('POSTGRES_HOST', default='localhost'),
        'PORT': config('POSTGRES_PORT', default='5432'),
        # Fail fast (5s) if the DB host is unreachable, instead of letting
        # runserver's migration check block on the OS-level TCP timeout
        # (~26-44s) before the connection error surfaces.
        'OPTIONS': {'connect_timeout': 5},
    }
}

#######################
# AUTHENTICATION CONFIGURATION
#######################

AUTH_USER_MODEL = "users.User"
ACCOUNT_ADAPTER = 'apps.users.adapter.MyAccountAdapter'
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_EMAIL_VERIFICATION = False
ACCOUNT_CONFIRM_EMAIL_ON_GET = True
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
ACCOUNT_UNIQUE_EMAIL = True

AUTHENTICATION_BACKENDS = (
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
)

# django-allauth configuration
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_EMAIL_VERIFICATION = 'mandatory'
ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS = 3
ACCOUNT_UNIQUE_EMAIL = True

# JWT Settings
REST_USE_JWT = True
JWT_AUTH_COOKIE = "jwt-auth"
JWT_VERIFY_EXPIRATION = False

SIMPLE_JWT = {
    # Keep users signed in with a 24h access token; refresh remains 1 day
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=24),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
}

#######################
# REST FRAMEWORK CONFIGURATION
#######################

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_SCHEMA_CLASS': 'rest_framework.schemas.coreapi.AutoSchema',
    'DEFAULT_VERSIONING_CLASS': 'rest_framework.versioning.NamespaceVersioning',
}

#######################
# INTERNATIONALIZATION
#######################

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

#######################
# STATIC FILES CONFIGURATION
#######################

# Static files (CSS, JavaScript, Images)
STATIC_URL = "/static/"
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# Base static directory in apps folder
STATIC_BASE = os.path.join(CORE_DIR, 'apps/static')

STATICFILES_DIRS = (
    STATIC_BASE,
)

# Media files (User uploaded content)
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(STATIC_BASE, 'media')

# Ensure Django serves files in debug mode
if DEBUG:
    SERVE_MEDIA_FILES = True

#######################
# EMAIL CONFIGURATION
#######################

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@app-domain.com')

#######################
# CELERY / REDIS CONFIG
#######################

# Broker and result backend (using Redis)
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/1')

# Serialization
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# Timezone
CELERY_TIMEZONE = 'UTC'

# Import tasks from the services package (we don't create a new Django app)
CELERY_IMPORTS = (
    'services.notification.tasks',
    'apps.users.tasks',
)

# Simple periodic schedule for demo: send server status every 5 minutes
from datetime import timedelta as _celery_timedelta

CELERY_BEAT_SCHEDULE = {
    'send-server-status-every-5-minutes': {
        'task': 'services.notification.tasks.send_admin_email',
        'schedule': _celery_timedelta(minutes=5),
        'args': (),
    },
    'users-list-every-5-seconds': {
        'task': 'apps.users.tasks.list_all_users',
        'schedule': _celery_timedelta(seconds=5),
        'args': (),
    },
    'cache-datetime-every-5-seconds': {
        'task': 'apps.users.tasks.cache_current_datetime',
        'schedule': _celery_timedelta(seconds=5),
        'args': (),
    },
}

#######################
# LOGGING CONFIGURATION
#######################

#######################
# SQL EXPLORER CONFIGURATION
#######################

EXPLORER_CONNECTIONS = {'Default': 'default'}
EXPLORER_DEFAULT_CONNECTION = 'default'
EXPLORER_PERMISSION_VIEW = lambda r: r.user.is_staff
EXPLORER_PERMISSION_CHANGE = lambda r: r.user.is_staff

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose'
        },
        'file': {
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOGS_DIR, 'django.log'),
            'formatter': 'verbose'
        }
    },
    'loggers': {
        '': {  # Root logger
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
        },
        'apps.infrastructure': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True,  # Allow propagation to root logger
        },
        'apps.users': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True,  # Allow propagation to root logger
        },
        'apps.subscriptions': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True,  # Allow propagation to root logger
        }
    }
}