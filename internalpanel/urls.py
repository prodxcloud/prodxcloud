from django.contrib import admin
from django.urls import include, path
from django.conf import settings
# DRF and SimpleJWT
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication
# Swagger / drf-yasg
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
# Apps URLs
# from apps.users import urls as users_urls
# from apps.users.urls import core_urlpatterns
# from apps.subscriptions import urls as subscriptions_urls # Comment out or remove this line
# from apps.infrastructure import urls as infrastructure_urls


# Import views
from .views import root_view

# Custom 404 handler
handler404 = 'internalpanel.views.handler404'

# Create a protected schema view that requires admin authentication
schema_view = get_schema_view(
    openapi.Info(
        title="vxcloud API",
        default_version='v1',
        description="vxcloud Multi-tenant Cloud Management Platform API",
        terms_of_service="https://app-domain.com/terms/",
        contact=openapi.Contact(email="support@app-domain.com"),
        license=openapi.License(name="Commercial License"),
    ),
    public=False,  # Set to False to require authentication
    permission_classes=[IsAdminUser],  # Only allow admin users
    authentication_classes=[
        JWTAuthentication,
        SessionAuthentication,
        BasicAuthentication
    ],
)

urlpatterns = [
    # Root endpoint
    path('', root_view, name='api-root'),
    # Admin and API documentation URLs
    # Next task is make this admin only accessible to our staff who as VPN or VPC
    path('secure/admin/', admin.site.urls),
    # Protected API documentation URLs - only accessible to admin users
    path('doc/v1/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('doc/v1/swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('doc/v1/data-browser/', include('data_browser.urls')),
    # SQL Explorer - write and execute SQL queries
    path('doc/v1/sql-explorer/', include('explorer.urls')),

]
