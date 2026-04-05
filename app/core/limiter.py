from slowapi import Limiter
from slowapi.util import get_remote_address


def _key_func(request) -> str:
    user = getattr(request.state, "current_user", None)
    if user and hasattr(user, "id"):
        return f"user:{user.id}"
    return get_remote_address(request)


limiter = Limiter(key_func=_key_func)
