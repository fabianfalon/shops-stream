"""
JWT para autenticación entre servicios.
Todos los servicios comparten el mismo secret para firmar y validar tokens.
"""
import time
from typing import Any

import jwt

ALGORITHM = "HS256"
DEFAULT_EXPIRY_SEC = 3600 * 24  # 24h


def create_access_token(
    payload: dict[str, Any],
    secret: str,
    expiry_sec: int = DEFAULT_EXPIRY_SEC,
) -> str:
    """Crea un access token JWT. payload debe incluir al menos 'sub' (user_id)."""
    now = int(time.time())
    claims = {**payload, "iat": now, "exp": now + expiry_sec}
    return jwt.encode(claims, secret, algorithm=ALGORITHM)


def decode_access_token(token: str, secret: str) -> dict[str, Any]:
    """Valida y decodifica el token. Lanza jwt.InvalidTokenError si es inválido."""
    return jwt.decode(token, secret, algorithms=[ALGORITHM])
