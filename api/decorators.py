from functools import wraps
from django.http import JsonResponse
from .utils import verify_supabase_token

def require_supabase_auth(view_func):
    # @wraps(view_func)
    async def wrapper(request, *args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return await JsonResponse({"error": "Missing Authorization header"}, status=401)

        token = auth_header.replace("Bearer ", "")
        payload = verify_supabase_token(token)

        if not payload:
            return await JsonResponse({"error": "Invalid or expired token"}, status=401)

        request.user_payload = payload  # attach user info for view use
        return await view_func(request, *args, **kwargs)
    return wrapper