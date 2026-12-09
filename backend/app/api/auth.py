import secrets
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, HTTPException, Request, Response

from app.core.config import get_settings
from app.schemas import LoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])

SESSION_COOKIE = "admin_session"
SESSION_TTL_SECONDS = 8 * 60 * 60  # 8 hours

LOGIN_WINDOW_SECONDS = 15 * 60  # 15 minutes
MAX_LOGIN_ATTEMPTS = 5

# In-memory stores are fine for a single-process dev deployment. Restarting the
# server clears every session and the login rate-limit counters.
_sessions: dict[str, datetime] = {}
_login_failures: dict[str, list[float]] = {}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _prune_sessions() -> None:
    now = _now()
    for token, expires_at in list(_sessions.items()):
        if expires_at <= now:
            _sessions.pop(token, None)


def _recent_failures(ip: str, now_ts: float) -> list[float]:
    cutoff = now_ts - LOGIN_WINDOW_SECONDS
    attempts = [ts for ts in _login_failures.get(ip, []) if ts >= cutoff]
    if attempts:
        _login_failures[ip] = attempts
    else:
        _login_failures.pop(ip, None)
    return attempts


def require_admin(admin_session: str | None = Cookie(default=None)) -> str:
    """Read the admin_session cookie and reject missing/expired sessions."""
    _prune_sessions()
    if not admin_session:
        raise HTTPException(status_code=401, detail="Admin authentication required")

    expires_at = _sessions.get(admin_session)
    if expires_at is None or expires_at <= _now():
        _sessions.pop(admin_session, None)
        raise HTTPException(status_code=401, detail="Admin authentication required")

    return admin_session


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response):
    settings = get_settings()
    if not settings.admin_user or not settings.admin_password:
        raise HTTPException(status_code=500, detail="Admin credentials are not configured")

    ip = _client_ip(request)
    now_ts = time.time()
    failures = _recent_failures(ip, now_ts)
    if len(failures) >= MAX_LOGIN_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Please try again later.",
        )

    username_ok = secrets.compare_digest(
        payload.username.encode("utf-8"), settings.admin_user.encode("utf-8")
    )
    password_ok = secrets.compare_digest(
        payload.password.encode("utf-8"), settings.admin_password.encode("utf-8")
    )

    if not (username_ok and password_ok):
        failures.append(now_ts)
        _login_failures[ip] = failures
        raise HTTPException(status_code=401, detail="Invalid username or password")

    _login_failures.pop(ip, None)
    _prune_sessions()

    token = secrets.token_urlsafe(32)
    _sessions[token] = _now() + timedelta(seconds=SESSION_TTL_SECONDS)

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=SESSION_TTL_SECONDS,
        httponly=True,
        samesite="lax",
        secure=request.url.scheme == "https",
        path="/",
    )
    return {"ok": True}


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    admin_session: str | None = Cookie(default=None),
):
    if admin_session:
        _sessions.pop(admin_session, None)

    response.delete_cookie(
        key=SESSION_COOKIE,
        path="/",
        samesite="lax",
        secure=request.url.scheme == "https",
    )
    return {"ok": True}
