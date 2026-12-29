import jwt 
from django.contrib.auth.models import User 
from rest_framework.authentication import BaseAuthentication , get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from .tokens import decode_token

class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        parts = get_authorization_header(request).split()
        if not parts or parts[0].lower() != b"bearer":
            return None 
        if len(parts) != 2:
            raise AuthenticationFailed("Invalid Authorization header")
        try:
            payload = decode_token(parts[1],"access")
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token expired")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Invalid Token")
        user = User.objects.filter(pk=payload["sub"],is_active=True).first()
        if user is None:
            raise AuthenticationFailed("User not found")
        return (user,payload)
    def authenticate_header(self, request):
        return "Bearer" 