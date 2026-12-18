# vxcloud API Key Authentication

## Overview

The vxcloud Developer API Key system allows users to generate API keys from the Developer Portal and use them to authenticate programmatic access to vxcloud services including Terminal, Chat, Infrastructure Management, and more.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    vxcloud Developer Portal                       │
│                   (Frontend - React/Next.js)                     │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        │ 1. User generates API key
                        ↓
┌─────────────────────────────────────────────────────────────────┐
│              API Key Management Service                          │
│              (Backend - Django REST Framework)                   │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  APIKeyViewSet                                          │   │
│  │  - Create API key (returns token ONCE)                 │   │
│  │  - List keys (masked)                                   │   │
│  │  - Regenerate token                                     │   │
│  │  - Delete/deactivate key                                │   │
│  │  - Usage statistics                                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  APIKey Model                                           │   │
│  │  - user: ForeignKey to User                             │   │
│  │  - token_hash: Hashed token (SHA-256)                   │   │
│  │  - scopes: Permissions/capabilities                     │   │
│  │  - environment: DEV/PROD                                │   │
│  │  - rate_limit: Requests per hour                        │   │
│  │  - expires_at: Expiration date                          │   │
│  │  - usage_count: Total requests made                     │   │
│  │  - last_used_at: Last usage timestamp                   │   │
│  └─────────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        │ 2. User includes API key in requests
                        ↓
┌─────────────────────────────────────────────────────────────────┐
│           API Key Authentication Middleware                      │
│           (apps.users.authentication)                            │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  APIKeyAuthentication                                   │   │
│  │  1. Extract key from Authorization or X-API-Key header │   │
│  │  2. Validate format (must start with xc_)              │   │
│  │  3. Check against database (token hash)                │   │
│  │  4. Verify not expired                                  │   │
│  │  5. Check IP allowlist (if configured)                 │   │
│  │  6. Verify rate limits                                  │   │
│  │  7. Update usage stats                                  │   │
│  │  8. Return authenticated user                           │   │
│  └─────────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────────┘
                        │
                        │ 3. Authenticated request to services
                        ↓
┌─────────────────────────────────────────────────────────────────┐
│                    vxcloud Services                               │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Terminal    │  │  Chat/AI     │  │Infrastructure│          │
│  │   Service    │  │   Service    │  │  Management  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Frontend (Developer Portal)

**Location:** `vxcloud-frontend/app/pages/developer/page.tsx`

**Features:**
- Generate new API keys with custom configuration
- View existing keys (masked for security)
- Regenerate keys (old key immediately invalidated)
- Delete/deactivate keys
- View usage statistics
- Environment selection (Development/Production)
- Permission/scope configuration
- Expiry date settings

**API Service:** `vxcloud-frontend/app/services/developerApiService.ts`

### 2. Backend Models

**Location:** `vxcloud-backend/apps/users/models.py`

**APIKey Model Fields:**
```python
class APIKey(models.Model):
    id = UUIDField(primary_key=True)
    user = ForeignKey(User)  # Owner of the key
    environment = CharField(choices=['DEVELOPMENT', 'PRODUCTION'])
    name = CharField()  # User-friendly label
    description = TextField()  # Optional description
    token_hash = CharField(unique=True)  # Hashed token (NEVER plain text)
    
    # Permissions & Security
    scopes = JSONField()  # e.g., ['read:resources', 'write:vms']
    allowed_services = JSONField()  # Services this key can access
    disallowed_services = JSONField()  # Services explicitly blocked
    allowed_ips = JSONField()  # Optional IP allowlist
    is_read_only = BooleanField()  # Read-only access flag
    
    # Rate Limiting
    rate_limit = IntegerField()  # Requests per hour
    
    # Usage Tracking
    usage_count = PositiveIntegerField()
    last_used_at = DateTimeField()
    last_ip = CharField()
    
    # Lifecycle
    created_at = DateTimeField(auto_now_add=True)
    expires_at = DateTimeField()  # Optional expiration
    is_active = BooleanField()
```

**Key Methods:**
- `set_token(raw_token)` - Hash and store a new token
- `check_token(raw_token)` - Verify a token against the hash

### 3. API Key Management Views

**Location:** `vxcloud-backend/apps/users/views.py`

**Endpoints:**
```
GET    /api/v1/auth/developer/keys/              - List user's keys
POST   /api/v1/auth/developer/keys/              - Create new key
GET    /api/v1/auth/developer/keys/{id}/         - Get key details
PUT    /api/v1/auth/developer/keys/{id}/         - Update key
PATCH  /api/v1/auth/developer/keys/{id}/         - Partial update
DELETE /api/v1/auth/developer/keys/{id}/         - Deactivate key
POST   /api/v1/auth/developer/keys/{id}/regenerate/ - Regenerate token
GET    /api/v1/auth/developer/keys/statistics/   - Usage statistics
```

**Security Features:**
- Token shown only ONCE upon creation
- Soft delete (deactivation) maintains audit trail
- Token hash never exposed in responses
- Automatic usage tracking

### 4. Authentication Middleware

**Location:** `vxcloud-backend/apps/users/authentication.py`

**Classes:**

#### `APIKeyAuthentication`
Main authentication class for API key validation.

**Authentication Flow:**
1. Extract API key from request headers:
   - `Authorization: Bearer xc_live_...`
   - `X-API-Key: xc_live_...`
2. Validate key format (must start with `xc_`)
3. Find matching key in database by checking hash
4. Verify key is active and not expired
5. Check IP allowlist (if configured)
6. Verify rate limits
7. Update usage statistics (count, timestamp, IP)
8. Return authenticated user and API key object

**Usage in Views:**
```python
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from apps.users.authentication import APIKeyAuthentication

class MyAPIView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # request.user is the API key owner
        # request.auth is the APIKey instance
        return Response({'user': request.user.email})
```

#### `APIKeyOrSessionAuthentication`
Composite authentication that tries API key first, then session auth.

**Use Case:** Endpoints that accept both programmatic (API key) and browser-based (session) access.

```python
from apps.users.authentication import APIKeyOrSessionAuthentication

class FlexibleAPIView(APIView):
    authentication_classes = [APIKeyOrSessionAuthentication]
    permission_classes = [IsAuthenticated]
```

## User Workflow

### 1. Generate API Key

**Frontend Flow:**
```typescript
import { createAPIKey } from '@/app/services/developerApiService';

const newKey = await createAPIKey({
  name: 'Production API',
  environment: 'PRODUCTION',
  scopes: ['read:resources', 'write:vms'],
  rate_limit: 5000,
  expires_in_days: 90
});

// newKey.token contains the full key - save it securely!
console.log('Save this key:', newKey.token);
// Output: xc_live_abc123xyz789...
```

**Backend Flow:**
1. User submits create request
2. Backend generates random token: `xc_{environment}_{random_40_chars}`
3. Token is hashed using `make_password()` (SHA-256)
4. Hash is stored in database
5. Full token returned ONCE in response
6. User must save token - cannot be retrieved again

### 2. Use API Key

**Python Example:**
```python
import requests

API_KEY = "xc_live_your_key_here"
BASE_URL = "https://api.vxcloud.io/v1"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# List VMs
response = requests.get(f"{BASE_URL}/infrastructure/vms", headers=headers)
vms = response.json()

# Execute terminal command
command = {
    "vm_id": "vm-123",
    "command": "ls -la"
}
response = requests.post(
    f"{BASE_URL}/terminal/execute",
    json=command,
    headers=headers
)
```

**JavaScript/Node.js Example:**
```javascript
const axios = require('axios');

const api = axios.create({
  baseURL: 'https://api.vxcloud.io/v1',
  headers: {
    'Authorization': `Bearer ${process.env.vxcloud_API_KEY}`,
    'Content-Type': 'application/json'
  }
});

// Access chat service
const chat = await api.post('/chat/message', {
  message: 'Deploy my application',
  context: 'infrastructure'
});

// Manage infrastructure
const vms = await api.get('/infrastructure/vms');
```

**cURL Example:**
```bash
curl -X GET \
  -H "Authorization: Bearer xc_live_your_key_here" \
  -H "Content-Type: application/json" \
  https://api.vxcloud.io/v1/infrastructure/vms
```

### 3. Monitor Usage

Users can view usage statistics in the Developer Portal:
- Total requests made with this key
- Last used timestamp
- Last IP address
- Active/inactive status
- Days until expiry

## Security Considerations

### Token Storage
- **Database:** Only hash stored, never plain text
- **Transport:** Only shown once upon creation
- **Client:** User responsible for secure storage (environment variables, secret managers)

### Token Format
```
xc_{environment}_{random_40_chars}

Examples:
xc_live_abc123def456ghi789jkl012mno345pqr678stu
xc_dev_xyz987uvw654rst321qpo098nml765kji432
```

### Hashing
- Uses Django's `make_password()` (SHA-256 by default)
- Same security as user passwords
- Cannot be reversed to get original token

### Rate Limiting
- Per-key rate limits configurable
- Default: 1000 requests/hour
- Headers returned:
  - `X-RateLimit-Limit`: Total allowed per window
  - `X-RateLimit-Remaining`: Requests left
  - `X-RateLimit-Reset`: When window resets

### IP Allowlisting
- Optional per-key configuration
- Restricts usage to specific IP addresses
- Useful for server-to-server communication

### Expiration
- Optional expiry date
- Automatically enforced by authentication middleware
- Cannot be extended (must regenerate)

## Integration with vxcloud Services

### Supported Services

All vxcloud services can use API key authentication by including the authentication class:

```python
from apps.users.authentication import APIKeyAuthentication

class TerminalExecuteView(APIView):
    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # request.user authenticated via API key
        # request.auth contains the APIKey object
        vm_id = request.data.get('vm_id')
        command = request.data.get('command')
        
        # Execute command on user's VM
        result = execute_ssh_command(vm_id, command)
        return Response(result)
```

### Services Integration Points

1. **Terminal Service**
   - Execute commands via API
   - Upload/download files
   - Manage SSH sessions

2. **Chat/AI Service**
   - Send messages programmatically
   - Access AI assistants
   - Automate workflows

3. **Infrastructure Management**
   - Create/delete VMs
   - Manage networks
   - Configure storage

4. **Billing & Usage**
   - Query usage data
   - Download invoices
   - Update payment methods

## Best Practices

### For Users

1. **Secure Storage**
   ```bash
   # Store in environment variables
   export vxcloud_API_KEY="xc_live_your_key"
   
   # Use secret managers
   aws secretsmanager get-secret-value --secret-id vxcloud-api-key
   ```

2. **Key Rotation**
   - Rotate keys every 90 days
   - Use regenerate endpoint for zero-downtime rotation
   - Keep old key active until new key is deployed

3. **Environment Separation**
   - Use DEV keys for development/testing
   - Use PROD keys only in production
   - Never commit keys to version control

4. **Minimal Scopes**
   - Grant only necessary permissions
   - Use read-only keys where possible
   - Create separate keys for different services

### For Developers

1. **Always Include Authentication**
   ```python
   from apps.users.authentication import APIKeyAuthentication
   
   class MyAPIView(APIView):
       authentication_classes = [APIKeyAuthentication]
       permission_classes = [IsAuthenticated]
   ```

2. **Check Scopes**
   ```python
   def post(self, request):
       api_key = request.auth
       if 'write:vms' not in api_key.scopes:
           return Response(
               {'error': 'Insufficient permissions'},
               status=403
           )
   ```

3. **Respect Rate Limits**
   - Return proper rate limit headers
   - Implement caching where appropriate
   - Provide meaningful error messages

4. **Audit Logging**
   ```python
   logger.info(
       f"API key {api_key.name} executed action",
       extra={
           'user': request.user.email,
           'action': 'vm_create',
           'ip': api_key.last_ip
       }
   )
   ```

## Troubleshooting

### Common Errors

#### 401 Unauthorized: Invalid API key
```json
{
  "detail": "Invalid API key"
}
```
**Causes:**
- Typo in API key
- Key has been deactivated
- Key has been deleted

**Solution:** Verify key in Developer Portal, regenerate if needed

#### 401 Unauthorized: API key has expired
```json
{
  "detail": "API key has expired"
}
```
**Causes:**
- Key passed expiration date

**Solution:** Generate new key or regenerate existing one

#### 401 Unauthorized: IP address not allowed
```json
{
  "detail": "IP address not allowed for this API key"
}
```
**Causes:**
- Request from IP not in allowlist

**Solution:** Update key's allowed IPs or make request from allowed IP

#### 429 Too Many Requests: Rate limit exceeded
```json
{
  "detail": "Rate limit exceeded"
}
```
**Causes:**
- Too many requests in time window

**Solution:** Wait for rate limit reset or request higher limits

## Testing

### Unit Tests

```python
from django.test import TestCase
from apps.users.models import User, APIKey
from apps.users.authentication import APIKeyAuthentication
from rest_framework.test import APIRequestFactory

class APIKeyAuthenticationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@vxcloud.io',
            password='testpass'
        )
        self.api_key = APIKey.objects.create(
            user=self.user,
            name='Test Key',
            environment='DEVELOPMENT'
        )
        self.token = 'xc_dev_test_token_123'
        self.api_key.set_token(self.token)
        self.api_key.save()
        
    def test_valid_api_key(self):
        factory = APIRequestFactory()
        request = factory.get('/api/test/', HTTP_AUTHORIZATION=f'Bearer {self.token}')
        
        auth = APIKeyAuthentication()
        user, api_key = auth.authenticate(request)
        
        self.assertEqual(user, self.user)
        self.assertEqual(api_key, self.api_key)
        
    def test_invalid_api_key(self):
        factory = APIRequestFactory()
        request = factory.get('/api/test/', HTTP_AUTHORIZATION='Bearer invalid_key')
        
        auth = APIKeyAuthentication()
        with self.assertRaises(AuthenticationFailed):
            auth.authenticate(request)
```

### Integration Tests

```python
from rest_framework.test import APIClient

class APIKeyIntegrationTest(TestCase):
    def test_create_vm_with_api_key(self):
        # Create API key
        client = APIClient()
        client.force_authenticate(user=self.user)
        
        response = client.post('/api/v1/auth/developer/keys/', {
            'name': 'Test Key',
            'environment': 'DEVELOPMENT',
            'scopes': ['write:vms']
        })
        token = response.data['token']
        
        # Use API key to create VM
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        response = client.post('/api/v1/infrastructure/vms/', {
            'name': 'test-vm',
            'instance_type': 't2.micro'
        })
        
        self.assertEqual(response.status_code, 201)
```

## Maintenance

### Database Cleanup

Periodically clean up expired and inactive keys:

```python
from django.core.management.base import BaseCommand
from apps.users.models import APIKey
from django.utils import timezone

class Command(BaseCommand):
    help = 'Clean up expired API keys'
    
    def handle(self, *args, **options):
        # Find expired keys
        expired = APIKey.objects.filter(
            expires_at__lte=timezone.now(),
            is_active=True
        )
        count = expired.update(is_active=False)
        self.stdout.write(f'Deactivated {count} expired keys')
```

### Monitoring

Monitor API key usage for security and performance:

```python
# Alert on suspicious activity
if api_key.usage_count > api_key.rate_limit * 24:  # Daily limit
    send_alert(f'High usage detected: {api_key.name}')

# Track authentication failures
logger.warning(
    'Failed authentication attempt',
    extra={'ip': client_ip, 'user_agent': request.META.get('HTTP_USER_AGENT')}
)
```

## Future Enhancements

1. **Redis-based Rate Limiting**
   - More accurate rate limiting
   - Distributed rate limiting across servers

2. **Webhook Notifications**
   - Alert on key expiration
   - Notify on unusual usage patterns

3. **Key Rotation Automation**
   - Automatic rotation reminders
   - Zero-downtime rotation workflow

4. **Advanced Permissions**
   - Resource-level permissions
   - Time-based restrictions
   - Geographic restrictions

5. **API Key Analytics**
   - Detailed usage dashboards
   - Cost attribution
   - Performance metrics

