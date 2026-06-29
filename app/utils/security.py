from datetime import datetime, timedelta

import bcrypt
from jose import jwt

from app.config import settings

# ---------------------------------------------------------------------------
# Password hashing — using bcrypt directly (passlib 1.7.4 is incompatible
# with bcrypt>=4.0.0 due to its internal detect_wrap_bug() initialisation
# test, which intentionally passes a 100-byte password that bcrypt 4.0.0+
# rejects with ValueError).  Direct bcrypt calls produce the same $2b$ hashes.
# ---------------------------------------------------------------------------

def hash_password(plain: str) -> str:
    """Return a bcrypt hash of *plain* as a UTF-8 string."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches the stored bcrypt *hashed* password."""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ---------------------------------------------------------------------------
# JWT token creation
# ---------------------------------------------------------------------------

def create_access_token(data: dict) -> str:
    """
    Create a signed JWT.

    :param data: Arbitrary claims to embed in the token payload.
    :returns:    Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(
        minutes=settings.jwt.access_token_expire_minutes
    )
    to_encode["exp"] = expire
    return jwt.encode(
        to_encode,
        settings.jwt.secret_key,
        algorithm=settings.jwt.algorithm,
    )
