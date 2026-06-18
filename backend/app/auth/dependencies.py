from typing import Optional

from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database.supabase import get_user_from_access_token

security = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Unauthorized") -> HTTPException:
    return HTTPException(status_code=401, detail=detail)


async def verify_supabase_token(
    cred: Optional[HTTPAuthorizationCredentials] = Security(security),
):
    """Verify the incoming `Authorization: Bearer <token>` header against
    Supabase and return the user payload.

    Raises 401 on missing or invalid tokens.
    """
    if cred is None or not cred.credentials:
        raise _unauthorized("Missing Authorization header")

    token = cred.credentials

    user = get_user_from_access_token(token)
    if not user:
        raise _unauthorized("Invalid or expired token")

    return user


def get_current_user(user=Depends(verify_supabase_token)):
    """FastAPI dependency that yields the current authenticated user dict.

    Use in routes as `current_user=Depends(get_current_user)`.
    """
    return user
