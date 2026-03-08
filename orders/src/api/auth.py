"""Dependencia de autenticación JWT para Orders."""
from uuid import UUID

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from shared.auth import decode_access_token_rs256
from src.config import settings

_security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_security),
) -> UUID:
    """Valida el Bearer token y devuelve el user_id (sub). 401 si falta o es inválido."""
    if not credentials or credentials.credentials is None:
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    token = credentials.credentials.strip()
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    try:
        payload = decode_access_token_rs256(token, settings.jwt_public_key_path)
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(status_code=401, detail="Invalid token")
        return UUID(sub)
    except Exception as exc:
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(status_code=401, detail="Invalid or expired token")
