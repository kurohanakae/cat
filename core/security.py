import hashlib
import ipaddress
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

class CATSecurityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        if request.method == 'POST' and path in ('/api/v1/auth/login/', '/api/v1/workspace/ask/'):
            ip = request.META.get('REMOTE_ADDR', '')
            if getattr(settings, 'CAT_PRODUCTION', False) and ip in ('127.0.0.1', '::1'):
                ip = request.META.get('HTTP_X_REAL_IP', '')
            try: ip = str(ipaddress.ip_address(ip))
            except ValueError: ip = 'unknown'
            key = 'cat:rate:' + hashlib.sha256((path+'|'+ip).encode()).hexdigest()
            limit = 10 if path.endswith('/login/') else 5
            try:
                if cache.add(key, 1, timeout=60): attempts=1
                else:
                    try: attempts=cache.incr(key)
                    except ValueError:
                        cache.add(key, 1, timeout=60); attempts=1
            except Exception:
                return JsonResponse({'detail':'Security service unavailable.'}, status=503, headers={'Cache-Control':'no-store'})
            if attempts > limit:
                return JsonResponse({'detail':'Too many requests.'}, status=429, headers={'Retry-After':'60','Cache-Control':'no-store'})
        response=self.get_response(request)
        response['X-Content-Type-Options']='nosniff'
        response['X-Frame-Options']='DENY'
        response['Referrer-Policy']='same-origin'
        response['Permissions-Policy']='camera=(), microphone=(), geolocation=(), payment=()'
        if path.startswith('/api/'):
            response['Cache-Control']='private, no-store'
        return response
