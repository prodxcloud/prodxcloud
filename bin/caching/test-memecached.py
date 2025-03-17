from django.core.cache import cache

# Test caching a Unicode key and a complex object
cache.set('test_unicode_key_キー', {'message': 'Hello, Memcached!'})
print(cache.get('test_unicode_key_キー'))  # Should output: {'message': 'Hello, Memcached!'}

