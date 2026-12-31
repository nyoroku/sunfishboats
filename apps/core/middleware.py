"""Request ID, strict security headers, and safe UTM attribution middleware.

Explicitly avoids Vela's dynamic CSRF_TRUSTED_ORIGINS mutation bug.
"""
import uuid
from django.conf import settings

UTM_KEYS = ('utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term')


class RequestIDAndSecurityHeadersMiddleware:
    CSP_PUBLIC = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: https:; "
        "font-src 'self' data:; "
        "connect-src 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "object-src 'none'"
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        req_id = request.headers.get('X-Request-ID') or uuid.uuid4().hex[:16]
        request.sunfish_request_id = req_id

        response = self.get_response(request)
        response['X-Request-ID'] = req_id
        response.setdefault('X-Content-Type-Options', 'nosniff')
        response.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=(), interest-cohort=()')
        response.setdefault('Cross-Origin-Opener-Policy', 'same-origin')

        if not getattr(settings, 'ALLOW_INDEXING', False):
            response.setdefault('X-Robots-Tag', 'noindex, nofollow')

        if not request.path.startswith('/admin/'):
            response.setdefault('Content-Security-Policy', self.CSP_PUBLIC)

        return response


class AttributionMiddleware:
    """Captures sanitized, non-PII UTM campaign parameters into first-party session."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.GET.get('utm_source') and not request.session.get('sunfish_attribution'):
            request.session['sunfish_attribution'] = {
                k: request.GET.get(k, '').strip()[:100]
                for k in UTM_KEYS
                if request.GET.get(k, '').strip()
            }
            request.session['sunfish_landing_path'] = request.path[:200]
        elif not request.session.get('sunfish_landing_path') and request.method == 'GET':
            if not request.path.startswith(('/static/', '/media/', '/health/', '/admin/', '/staff/')):
                request.session['sunfish_landing_path'] = request.path[:200]

        request.sunfish_attribution = request.session.get('sunfish_attribution', {})
        request.sunfish_landing_path = request.session.get('sunfish_landing_path', request.path[:200])
        return self.get_response(request)
