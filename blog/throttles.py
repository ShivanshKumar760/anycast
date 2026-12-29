import os 
from rest_framework.throttling import SimpleRateThrottle

class AuthThrottle(SimpleRateThrottle):
    scope = "auth"
    def get_cache_key(self, request, view):
        ip = os.environ.get("FLY_APP_NAME") and request.headers.get("Fly-Client-IP")
        ip = ip or self.get_ident(request)
        return self.cache_format % {"scope":self.scope,"ident":ip}
    