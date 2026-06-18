"""Supabase client helpers for backend services.

Provides a long-lived service-role client, an anon client, and helpers
to create a user-scoped client from an access token.

Keep usage minimal: prefer the service client for privileged server-side
operations and the token-scoped client when acting on behalf of an
end-user (so RLS policies apply).
"""
from typing import Any, Optional

from supabase import create_client, Client

from app.config import settings


# Long-lived clients created at import time. These are lightweight wrappers
# that hold the project URL and the key. Creating them once avoids re-allocating
# HTTP clients repeatedly.
_service_client: Client = create_client(settings.supabase_url, settings.supabase_service_role_key)
_anon_client: Client = create_client(settings.supabase_url, settings.supabase_anon_key)


def get_service_client() -> Client:
    """Return the Supabase client authenticated with the service role key.

    Use this only for trusted server-side operations (migrations, background
    jobs, administrative actions). Service role keys bypass RLS and are
    sensitive.
    """
    return _service_client


def get_anon_client() -> Client:
    """Return a Supabase client authenticated with the anon/public key.

    This client is suitable for operations that mirror browser behavior.
    """
    return _anon_client


def create_client_from_access_token(access_token: str) -> Client:
    """Create a Supabase client scoped to the provided access token.

    The returned client will include the token as its auth key so requests
    will be evaluated under the user's RLS policies.
    """
    return create_client(settings.supabase_url, access_token)


def get_user_from_access_token(access_token: str) -> Optional[Any]:
    """Resolve the Supabase user object for a JWT access token.

    Returns whatever the underlying supabase client returns (usually a dict
    with a `user` or `data` key) or `None` if the token is invalid.
    This helper tolerates differences between minor versions of the
    `supabase` Python library.
    """
    client = create_client(settings.supabase_url, access_token)
    try:
        # Preferred signature: auth.get_user(access_token)
        resp = client.auth.get_user(access_token)
    except TypeError:
        # Older/newer wrappers may expect no args and read the configured key
        try:
            resp = client.auth.get_user()
        except Exception:
            return None
    except Exception:
        return None

    # Normalize a few possible response shapes.
    if resp is None:
        return None
    if isinstance(resp, dict):
        # supabase-py commonly returns {'data': {'user': ...}} or {'user': ...}
        if "user" in resp and resp["user"]:
            return resp["user"]
        if "data" in resp and isinstance(resp["data"], dict) and "user" in resp["data"]:
            return resp["data"]["user"]
        if "data" in resp:
            return resp["data"]
        return resp

    # Fallback: return raw response
    return resp


__all__ = [
    "get_service_client",
    "get_anon_client",
    "create_client_from_access_token",
    "get_user_from_access_token",
]
