"""Single-hop, loop-safe internal redirect middleware (GET/HEAD only, preserves permitted UTMs)."""
from urllib.parse import parse_qsl, urlencode
from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect
from django.utils.deprecation import MiddlewareMixin

from .models import Redirect

EXCLUDED_PREFIXES = ('/admin/', '/staff/', '/booking/', '/estimate/', '/static/', '/media/', '/health/')
PERMITTED_UTMS = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'}


def _is_safe_internal(target: str) -> bool:
    return bool(target and target.startswith('/') and not target.startswith('//'))


def _lookup(path: str):
    candidates = [path]
    if path.endswith('/') and len(path) > 1:
        candidates.append(path[:-1])
    elif not path.endswith('/'):
        candidates.append(path + '/')
    for c in candidates:
        obj = Redirect.objects.filter(old_path=c, is_active=True).first()
        if obj and _is_safe_internal(obj.new_path):
            return obj
    return None


class RedirectMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        if request.method not in ('GET', 'HEAD') or response.status_code != 404:
            return response
        if any(request.path.startswith(p) for p in EXCLUDED_PREFIXES):
            return response

        obj = _lookup(request.path)
        if not obj:
            return response

        target = obj.new_path
        status_code = obj.status_code
        visited = {request.path, obj.old_path}
        for _ in range(5):
            if target in visited:
                break
            visited.add(target)
            nxt = _lookup(target)
            if not nxt:
                break
            target = nxt.new_path

        if not _is_safe_internal(target) or target == request.path:
            return response

        qs = request.META.get('QUERY_STRING', '')
        if qs:
            kept = [(k, v) for k, v in parse_qsl(qs) if k in PERMITTED_UTMS]
            if kept:
                sep = '&' if '?' in target else '?'
                target = f'{target}{sep}{urlencode(kept)}'

        return HttpResponsePermanentRedirect(target) if status_code == 301 else HttpResponseRedirect(target)
