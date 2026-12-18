# API Key Authentication Integration Examples

This document provides practical examples of integrating API key authentication into vxcloud services.

## Table of Contents

1. [Basic View Integration](#basic-view-integration)
2. [Terminal Service Integration](#terminal-service-integration)
3. [Chat Service Integration](#chat-service-integration)
4. [Infrastructure Management](#infrastructure-management)
5. [Hybrid Authentication](#hybrid-authentication)
6. [Permission Checking](#permission-checking)
7. [Rate Limiting](#rate-limiting)
8. [Error Handling](#error-handling)

---

## Basic View Integration

### Simple API Endpoint

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.users.authentication import APIKeyAuthentication

class MyServiceView(APIView):
    """
    Basic API endpoint with API key authentication.
    """
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # request.user is authenticated via API key
        # request.auth contains the APIKey object
        
        user = request.user
        api_key = request.auth
        
        return Response({
            'user': user.email,
            'api_key_name': api_key.name,
            'environment': api_key.environment,
            'usage_count': api_key.usage_count
        })
```

### Using ViewSets

```python
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from apps.users.authentication import APIKeyAuthentication

class ResourceViewSet(viewsets.ModelViewSet):
    """
    ViewSet with API key authentication.
    """
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ResourceSerializer
    
    def get_queryset(self):
        # Only return resources owned by the API key's user
        return Resource.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # Automatically set the owner to the API key's user
        serializer.save(user=self.request.user)
```

---

## Terminal Service Integration

### Execute Command Endpoint

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from apps.users.authentication import APIKeyAuthentication
import logging

logger = logging.getLogger(__name__)

class TerminalExecuteView(APIView):
    """
    Execute terminal commands on user's VMs via API.
    
    POST /api/v1/terminal/execute
    {
        "vm_id": "vm-123",
        "command": "ls -la /home"
    }
    """
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        api_key = request.auth
        
        # Check scope permissions
        if 'execute:terminal' not in api_key.scopes:
            return Response(
                {'error': 'This API key does not have terminal execution permissions'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        vm_id = request.data.get('vm_id')
        command = request.data.get('command')
        
        if not vm_id or not command:
            return Response(
                {'error': 'vm_id and command are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify user owns the VM
        from apps.infrastructure.models import VM
        try:
            vm = VM.objects.get(id=vm_id, user=user)
        except VM.DoesNotExist:
            return Response(
                {'error': 'VM not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Execute command
        try:
            result = self._execute_ssh_command(vm, command)
            
            # Log the action
            logger.info(
                f"Terminal command executed via API key",
                extra={
                    'user': user.email,
                    'api_key': api_key.name,
                    'vm_id': vm_id,
                    'command': command[:50],  # Truncate for security
                }
            )
            
            return Response({
                'status': 'success',
                'output': result['stdout'],
                'error': result['stderr'],
                'exit_code': result['exit_code']
            })
            
        except Exception as e:
            logger.error(f"Terminal execution failed: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _execute_ssh_command(self, vm, command):
        """Execute SSH command on the VM."""
        import paramiko
        
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            ssh.connect(
                hostname=vm.public_ip,
                username=vm.ssh_username,
                key_filename=vm.ssh_key_path
            )
            
            stdin, stdout, stderr = ssh.exec_command(command)
            
            return {
                'stdout': stdout.read().decode(),
                'stderr': stderr.read().decode(),
                'exit_code': stdout.channel.recv_exit_status()
            }
        finally:
            ssh.close()
```

---

## Chat Service Integration

### Send Chat Message

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.users.authentication import APIKeyAuthentication

class ChatMessageView(APIView):
    """
    Send messages to vxcloud AI chat via API.
    
    POST /api/v1/chat/message
    {
        "message": "Deploy my application",
        "context": {
            "service": "infrastructure",
            "vm_id": "vm-123"
        }
    }
    """
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        api_key = request.auth
        
        # Check permissions
        if 'access:chat' not in api_key.scopes:
            return Response(
                {'error': 'This API key does not have chat access permissions'},
                status=403
            )
        
        message = request.data.get('message')
        context = request.data.get('context', {})
        
        # Process the message through AI
        response = self._process_chat_message(user, message, context)
        
        return Response({
            'message': response['message'],
            'actions': response.get('actions', []),
            'confidence': response.get('confidence', 0)
        })
    
    def _process_chat_message(self, user, message, context):
        """Process chat message through AI system."""
        # Your AI processing logic here
        return {
            'message': 'I understand you want to deploy your application.',
            'actions': ['deploy', 'configure'],
            'confidence': 0.95
        }
```

### WebSocket Chat (with API Key in Query Params)

```python
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from apps.users.models import APIKey
import logging

logger = logging.getLogger(__name__)

class ChatConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer for real-time chat with API key authentication.
    
    Connection: wss://api.vxcloud.io/ws/chat/?api_key=xc_live_...
    """
    
    async def connect(self):
        # Get API key from query params
        api_key_string = self.scope['query_string'].decode().split('api_key=')[-1]
        
        # Authenticate
        user, api_key = await self._authenticate_api_key(api_key_string)
        
        if not user:
            await self.close(code=4401)  # Unauthorized
            return
        
        # Check permissions
        if 'access:chat' not in api_key.scopes:
            await self.close(code=4403)  # Forbidden
            return
        
        self.user = user
        self.api_key = api_key
        self.room_name = f"chat_{user.id}"
        
        # Join room
        await self.channel_layer.group_add(
            self.room_name,
            self.channel_name
        )
        
        await self.accept()
        
        logger.info(f"WebSocket connected via API key: {api_key.name}")
    
    async def receive_json(self, content):
        message = content.get('message')
        
        # Process and broadcast message
        await self.channel_layer.group_send(
            self.room_name,
            {
                'type': 'chat_message',
                'message': message,
                'user': self.user.email
            }
        )
    
    @database_sync_to_async
    def _authenticate_api_key(self, api_key_string):
        """Authenticate API key."""
        from apps.users.authentication import APIKeyAuthentication
        from django.http import HttpRequest
        
        # Create fake request
        request = HttpRequest()
        request.META['HTTP_AUTHORIZATION'] = f'Bearer {api_key_string}'
        
        auth = APIKeyAuthentication()
        try:
            return auth.authenticate(request)
        except:
            return None, None
```

---

## Infrastructure Management

### VM Management Endpoint

```python
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.users.authentication import APIKeyAuthentication
from apps.infrastructure.models import VM
from apps.infrastructure.serializers import VMSerializer

class VMViewSet(viewsets.ModelViewSet):
    """
    Manage VMs via API.
    
    Endpoints:
    - GET    /api/v1/infrastructure/vms/
    - POST   /api/v1/infrastructure/vms/
    - GET    /api/v1/infrastructure/vms/{id}/
    - PUT    /api/v1/infrastructure/vms/{id}/
    - DELETE /api/v1/infrastructure/vms/{id}/
    - POST   /api/v1/infrastructure/vms/{id}/start/
    - POST   /api/v1/infrastructure/vms/{id}/stop/
    - POST   /api/v1/infrastructure/vms/{id}/reboot/
    """
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = VMSerializer
    
    def get_queryset(self):
        """Return only user's VMs."""
        return VM.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Create VM for authenticated user."""
        api_key = self.request.auth
        
        # Check permissions
        if 'write:vms' not in api_key.scopes:
            raise PermissionError('This API key cannot create VMs')
        
        # Check if read-only
        if api_key.is_read_only:
            raise PermissionError('This is a read-only API key')
        
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Start a VM."""
        vm = self.get_object()
        
        # Your VM start logic here
        vm.status = 'running'
        vm.save()
        
        return Response({
            'status': 'success',
            'vm_id': vm.id,
            'state': vm.status
        })
    
    @action(detail=True, methods=['post'])
    def stop(self, request, pk=None):
        """Stop a VM."""
        vm = self.get_object()
        
        # Your VM stop logic here
        vm.status = 'stopped'
        vm.save()
        
        return Response({
            'status': 'success',
            'vm_id': vm.id,
            'state': vm.status
        })
```

---

## Hybrid Authentication

### Support Both API Keys and Session Auth

```python
from apps.users.authentication import APIKeyOrSessionAuthentication

class HybridAPIView(APIView):
    """
    View that accepts both API key and browser session authentication.
    Useful for endpoints that need to work in both browser and programmatic contexts.
    """
    authentication_classes = [APIKeyOrSessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user = request.user
        auth_method = 'session' if request.auth is None else 'api_key'
        
        return Response({
            'user': user.email,
            'auth_method': auth_method,
            'api_key_name': request.auth.name if auth_method == 'api_key' else None
        })
```

---

## Permission Checking

### Check Scopes

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class ProtectedActionView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        api_key = request.auth
        
        # Check for specific scope
        required_scope = 'admin:manage'
        if required_scope not in api_key.scopes:
            return Response(
                {
                    'error': f'Missing required scope: {required_scope}',
                    'your_scopes': api_key.scopes
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if read-only
        if api_key.is_read_only:
            return Response(
                {'error': 'This is a read-only API key'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Perform action
        return Response({'status': 'success'})
```

### Custom Permission Class

```python
from rest_framework import permissions

class HasAPIKeyScope(permissions.BasePermission):
    """
    Custom permission to check API key scopes.
    
    Usage:
        class MyView(APIView):
            permission_classes = [HasAPIKeyScope]
            required_scopes = ['write:vms', 'read:billing']
    """
    
    def has_permission(self, request, view):
        # Check if authenticated via API key
        if not hasattr(request, 'auth') or request.auth is None:
            return False
        
        api_key = request.auth
        
        # Check if API key is active
        if not api_key.is_active:
            return False
        
        # Get required scopes from view
        required_scopes = getattr(view, 'required_scopes', [])
        
        # Check if API key has all required scopes
        return all(scope in api_key.scopes for scope in required_scopes)

# Usage
class VMCreateView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [HasAPIKeyScope]
    required_scopes = ['write:vms']
    
    def post(self, request):
        # User has the required scopes
        return Response({'status': 'VM created'})
```

---

## Rate Limiting

### Custom Rate Limiting

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

class RateLimitedView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        api_key = request.auth
        
        # Check rate limit
        if not self._check_rate_limit(api_key):
            return Response(
                {
                    'error': 'Rate limit exceeded',
                    'limit': api_key.rate_limit,
                    'window': '1 hour'
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        return Response({'data': 'your data'})
    
    def _check_rate_limit(self, api_key):
        """Check if API key is within rate limit."""
        cache_key = f'api_key_rate_limit:{api_key.id}'
        
        # Get current count
        count = cache.get(cache_key, 0)
        
        # Check limit
        if count >= api_key.rate_limit:
            return False
        
        # Increment count
        cache.set(cache_key, count + 1, 3600)  # 1 hour TTL
        
        return True
```

---

## Error Handling

### Comprehensive Error Handling

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.users.authentication import APIKeyAuthentication
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
import logging

logger = logging.getLogger(__name__)

class RobustAPIView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # Your logic here
            data = self._process_request(request)
            return Response(data)
            
        except AuthenticationFailed as e:
            logger.warning(f"Authentication failed: {str(e)}")
            return Response(
                {
                    'error': 'Authentication failed',
                    'detail': str(e),
                    'code': 'AUTH_FAILED'
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        except PermissionDenied as e:
            logger.warning(f"Permission denied: {str(e)}")
            return Response(
                {
                    'error': 'Permission denied',
                    'detail': str(e),
                    'code': 'PERMISSION_DENIED'
                },
                status=status.HTTP_403_FORBIDDEN
            )
            
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            return Response(
                {
                    'error': 'Internal server error',
                    'code': 'INTERNAL_ERROR'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _process_request(self, request):
        """Process the API request."""
        # Your implementation
        return {'status': 'success'}
```

---

## Testing

### Testing API Key Authentication

```python
from django.test import TestCase
from rest_framework.test import APIClient
from apps.users.models import User, APIKey

class APIKeyAuthenticationTest(TestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            email='test@vxcloud.io',
            password='testpass'
        )
        
        # Create API key
        self.api_key = APIKey.objects.create(
            user=self.user,
            name='Test Key',
            environment='DEVELOPMENT',
            scopes=['read:vms', 'write:vms']
        )
        self.token = 'xc_dev_test_token'
        self.api_key.set_token(self.token)
        self.api_key.save()
        
        self.client = APIClient()
    
    def test_authenticated_request(self):
        """Test that API key authentication works."""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        response = self.client.get('/api/v1/infrastructure/vms/')
        self.assertEqual(response.status_code, 200)
    
    def test_missing_api_key(self):
        """Test that requests without API key are rejected."""
        response = self.client.get('/api/v1/infrastructure/vms/')
        self.assertEqual(response.status_code, 401)
    
    def test_invalid_api_key(self):
        """Test that invalid API keys are rejected."""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid_key')
        response = self.client.get('/api/v1/infrastructure/vms/')
        self.assertEqual(response.status_code, 401)
    
    def test_scope_permissions(self):
        """Test that scope permissions are enforced."""
        # API key has 'read:vms' but not 'delete:vms'
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
        response = self.client.delete('/api/v1/infrastructure/vms/123/')
        self.assertEqual(response.status_code, 403)
```

---

## Summary

This document demonstrates how to integrate API key authentication into various vxcloud services. Key takeaways:

1. **Use `APIKeyAuthentication`** for API-only endpoints
2. **Use `APIKeyOrSessionAuthentication`** for hybrid endpoints
3. **Always check scopes** before performing sensitive operations
4. **Implement rate limiting** to prevent abuse
5. **Log all API key usage** for security and auditing
6. **Handle errors gracefully** with meaningful messages

For more details, see [API_KEY_AUTHENTICATION.md](./API_KEY_AUTHENTICATION.md).

