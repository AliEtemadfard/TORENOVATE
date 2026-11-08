"""Single-owner login for an initial CMS. Use a real IdP/roles if adding staff users."""

import hashlib
import hmac
import secrets
from typing import Final

from starlette.requests import Request
from starlette_admin.auth import AdminUser, AuthProvider, LoginFailed

from app.core.config import Settings

ITERATIONS: Final[int] = 600_000


def make_password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def check_password(password: str, stored: str) -> bool:
    try:
        algorithm, n, salt, expected = stored.split("$")
        count = int(n)
        if algorithm != "pbkdf2_sha256" or not 100_000 <= count <= 1_000_000:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), count)
        return hmac.compare_digest(actual, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False


def owner_session_is_valid(request: Request, settings: Settings) -> bool:
    password_hash = settings.admin_password_hash or ""
    return bool(
        request.session.get("owner") == settings.admin_username
        and request.session.get("credential_tag")
        == hashlib.sha256(password_hash.encode()).hexdigest()[:24]
    )


class OwnerAuth(AuthProvider):
    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings

    async def login(
        self, username: str, password: str, remember_me: bool, request: Request
    ) -> None:
        expected = self.settings.admin_username or ""
        password_hash = self.settings.admin_password_hash or ""
        # Constant-time comparison for both configured and failed usernames.
        user_ok = hmac.compare_digest(username, expected)
        pass_ok = check_password(password, password_hash)
        if not (user_ok and pass_ok):
            raise LoginFailed("Invalid username or password")
        request.session.clear()
        request.session["owner"] = expected
        # Invalidates prior signed sessions when the password hash changes.
        request.session["credential_tag"] = hashlib.sha256(password_hash.encode()).hexdigest()[:24]

    async def authenticate(self, request: Request) -> AdminUser | None:
        if owner_session_is_valid(request, self.settings):
            return AdminUser(username=self.settings.admin_username or "Owner")
        return None

    async def logout(self, request: Request) -> None:
        request.session.clear()
