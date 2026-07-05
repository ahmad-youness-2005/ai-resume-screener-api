from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.utils.jwt_utils import decode_access_token


def get_rate_limit_key(request: Request) -> str:
    authorization = request.headers.get("Authorization", "")
    if authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
        payload = decode_access_token(token)
        if payload and payload.get("sub"):
            return f"user:{payload['sub']}"

    return get_remote_address(request)


limiter = Limiter(key_func=get_rate_limit_key)
