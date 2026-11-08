"""Run: python scripts/make_admin_password.py (password is requested silently)."""

from getpass import getpass

from app.admin.security import make_password_hash

password = getpass("Owner password: ")
confirm = getpass("Confirm password: ")
if len(password) < 12 or password != confirm:
    raise SystemExit("Password must match and contain at least 12 characters")
print("ADMIN_PASSWORD_HASH=" + make_password_hash(password))
