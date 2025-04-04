"""
Users URLs Module

This module defines the URL patterns for the users app's API endpoints.
It handles user authentication, registration, profile management, and related functionality.

The URLs are organized as follows:
- /auth/ - Authentication and user management endpoints
- /auth/register/ - User registration
- /auth/login/ - User login (JWT token)
- /auth/token/refresh/ - JWT token refresh
- /auth/profile/ - User profile management
- /auth/google/ - Google OAuth authentication
- /auth/billings/ - Billing information
- /auth/nodes/ - InstaNodeBox management
- /auth/workspaces/ - Workspace management

All endpoints require authentication except for:
- /auth/register/
- /auth/login/
- /auth/token/refresh/
- /auth/google/

URL Patterns:
- /register/ - Register new user
- /login/ - Login and get JWT token
- /token/refresh/ - Refresh JWT token
- /profile/ - Get/update user profile
- /login/template/ - Template-based login view
- /google/ - Google OAuth authentication
- /billings/ - List billing information
- /nodes/ - List and create InstaNodeBoxes
- /nodes/<id>/ - Manage specific InstaNodeBox
- /nodes/<id>/set-default/ - Set default InstaNodeBox
- /workspaces/ - List and create workspaces
- /workspaces/<uuid>/ - Manage specific workspace
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserViewSet, 
    UserRegistrationView, 
    MyTokenObtainPairView, 
    CurrentUserView, 
    UserLoginTemplateView, 
    GoogleAuthView, 
    BillingListView,
    InstaNodeBoxViewSet
)
from apps.infrastructure.views import WorkspaceViewSet

# Create a router and register the UserViewSet
router = DefaultRouter()
router.register(r'users', UserViewSet)

# Define URL patterns for user authentication and management
urlpatterns = [
    # User registration endpoint
    path('register/', UserRegistrationView.as_view(), name='user-registration'),
    
    # JWT token endpoints
    path('login/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User profile endpoints
    path('profile/', CurrentUserView.as_view(), name='current_user'),
    
    # Template-based login view
    path('login/template/', UserLoginTemplateView.as_view(), name='login-template'),
    
    # Google authentication endpoint
    path('google/', GoogleAuthView.as_view(), name='google-auth'),
    
    # Billing list endpoint
    path('billings/', BillingListView.as_view(), name='billing-list'),

    # InstaNodeBox endpoints
    path('nodes/', InstaNodeBoxViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='instanodebox-list'),
    path('nodes/<int:pk>/', InstaNodeBoxViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='instanodebox-detail'),
    path('nodes/<int:pk>/set-default/', InstaNodeBoxViewSet.as_view({
        'post': 'set_default'
    }), name='instanodebox-set-default'),
    
    # Workspace endpoints
    path('workspaces/', WorkspaceViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='workspace-list'),
    path('workspaces/<uuid:pk>/', WorkspaceViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='workspace-detail'),

    # Include all router URLs
    path('', include(router.urls)),
]
