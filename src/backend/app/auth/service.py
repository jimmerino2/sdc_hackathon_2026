from supabase import Client, create_client

from app.config import get_settings


class AuthFailure(Exception):
    """A Supabase auth problem to report to the caller; carries the HTTP status."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def _client() -> Client:
    """A new client per call: sign-in stores the session on the client, so sharing one would mix users."""
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_key:
        raise AuthFailure(503, "SUPABASE_URL and SUPABASE_KEY are not set.")
    return create_client(settings.supabase_url, settings.supabase_key)
