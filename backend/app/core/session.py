import hashlib
import os
import re
import secrets

from fastapi import Request, Response

SESSION_COOKIE_NAME = "iam_session"
SESSION_MAX_AGE_SECONDS = 8 * 60 * 60  # 8 hours
_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_-]{43}")


def _hash_token(token: str) -> str:
    # Only the hash is stored, so the database never holds a usable token.
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _is_valid_token(token: str | None) -> bool:
    return bool(token) and _TOKEN_PATTERN.fullmatch(token) is not None


def _cookie_secure() -> bool:
    # Set IAM_COOKIE_SECURE=true when served over HTTPS.
    return os.getenv("IAM_COOKIE_SECURE", "false").lower() == "true"


def get_owner_id(request: Request) -> str | None:
    """Read-only: owner for this browser, or None (owns nothing)."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not _is_valid_token(token):
        return None
    return _hash_token(token)


def get_or_create_owner_id(request: Request, response: Response) -> str:
    """Used when starting a scan: reuse the cookie or create a new one."""
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not _is_valid_token(token):
        token = secrets.token_urlsafe(32)
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=token,
            max_age=SESSION_MAX_AGE_SECONDS,
            httponly=True,      # JavaScript cannot read it
            samesite="lax",
            secure=_cookie_secure(),
            path="/",
        )
    return _hash_token(token)