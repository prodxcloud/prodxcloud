from django.http import JsonResponse

def handler404(request, exception):
    """
    Custom 404 handler that returns a JSON response
    """
    return JsonResponse({
        'error': 'Not Found',
        'message': 'The requested resource was not found on this server.'
    }, status=404)

def root_view(request):
    """
    Root endpoint view
    """
    return JsonResponse({
        'message': 'vxcloud Multi-tenant SaaS Platform API',
        'version': 'v1',
        'status': 'active',
        'endpoints': {
            'api': '/api/v1/',
            'auth': '/api/v1/auth/',
            'infrastructure': '/api/v1/infrastructure/',
            'documentation': '/doc/v1/swagger/'
        }
    }) 