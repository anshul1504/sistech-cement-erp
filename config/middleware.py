"""Pages and API answers carry user-specific data and per-request CSRF tokens: never let a shared proxy cache them.

Some ISPs run transparent HTTP caches; without a Cache-Control header they stored a sign-in page and served the same CSRF
token to everyone. Static files are served earlier by WhiteNoise with their own long cache headers and never reach here.
"""
from django.utils.cache import patch_cache_control


class PrivateNoCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if not response.has_header('Cache-Control'):
            patch_cache_control(response, private=True, no_cache=True)
        return response
