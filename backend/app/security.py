from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet
from fastapi import HTTPException

from app.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_access_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.now(timezone.utc)
        + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_access_token(token: str) -> str | None:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])["sub"]
    except jwt.InvalidTokenError:
        return None


def _fernet() -> Fernet:
    # An HTTPException, so a request answers with this text instead of a bare 500.
    problem = "is not set" if not settings.fernet_key else "is not a valid Fernet key"
    try:
        return Fernet(settings.fernet_key.encode())
    except ValueError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                f"The server cannot store or read provider keys: FERNET_KEY {problem}. "
                "Ask the administrator to set it in .env (see the README) and restart."
            ),
        ) from exc


def encrypt_secret(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt_secret(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()
