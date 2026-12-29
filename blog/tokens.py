import uuid 
from datetime import timedelta,datetime,timezone

import jwt 
from django.conf import settings
from .models import RefreshToken

def _encode(user_id,token_type,lifetime):
    now = datetime.now(timezone.utc)
    payload = {
        "sub":str(user_id),
        "type":token_type,
        "jti":str(uuid.uuid4()),
        "iss":settings.JWT_ISSUER,
        "iat":now,
        "exp":now+lifetime,
    }
    token = jwt.encode(payload,settings.JWT_SECRET,algorithm=settings.JWT_ALGORITHM)
    return token , payload 

def decode_token(token,expected_type):
    payload = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITHM],
        issuer=settings.JWT_ISSUER,
        options={"require":["sub","type","jti","iss","iat","exp"]},
    )

    if payload["type"] != expected_type:
        raise jwt.InvalidTokenError("Wrong token type")
    return payload


def issue_pair(user):
    access , _ = _encode(user.pk,"access",settings.ACCESS_TOKEN_LIFETIME)
    refresh , payload = _encode(user.pk,"refresh",settings.REFRESH_TOKEN_LIFETIME)
    RefreshToken.objects.create(
        jti=payload["jti"],user=user,expires_at=payload["exp"]
    )
    return {"access":access,"refresh":refresh}