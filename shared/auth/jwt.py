"""
JWT para autenticación entre servicios.
"""
import os
import time
from pathlib import Path
from typing import Any

import jwt

ALGORITHM_HS256 = "HS256"
ALGORITHM_RS256 = "RS256"
DEFAULT_EXPIRY_SEC = 3600 * 24  # 24h


def _load_pem(key_or_path: str) -> str:
    """Si key_or_path es PEM (contiene -----BEGIN), lo devuelve; si es path, lee el archivo."""
    s = key_or_path.strip()
    if "-----BEGIN" in s:
        return s
    path = Path(s)
    if path.is_file():
        return path.read_text()
    # Path relativo que no existe: en Docker WORKDIR puede ser /app/users; las claves están en /app/shared/
    if not path.is_absolute() and os.environ.get("PYTHONPATH"):
        for base in os.environ["PYTHONPATH"].split(os.pathsep):
            base = base.strip()
            if not base:
                continue
            candidate = Path(base) / s
            if candidate.is_file():
                return candidate.read_text()
    raise FileNotFoundError(
        f"Clave PEM no encontrada: {s!r}. "
        "Asegurate de ejecutar scripts/generate_jwt_keys.py y, en Docker, montar shared/auth/keys."
    )


def create_access_token(
    payload: dict[str, Any],
    secret: str,
    expiry_sec: int = DEFAULT_EXPIRY_SEC,
) -> str:
    """Crea un access token JWT con HS256 (secret compartido). payload debe incluir 'sub' (user_id)."""
    now = int(time.time())
    claims = {**payload, "iat": now, "exp": now + expiry_sec}
    return jwt.encode(claims, secret, algorithm=ALGORITHM_HS256)


def decode_access_token(token: str, secret: str) -> dict[str, Any]:
    """Valida y decodifica el token HS256. Lanza jwt.InvalidTokenError si es inválido."""
    return jwt.decode(token, secret, algorithms=[ALGORITHM_HS256])


def create_access_token_rs256(
    payload: dict[str, Any],
    private_key_pem_or_path: str,
    expiry_sec: int = DEFAULT_EXPIRY_SEC,
) -> str:
    """Crea un access token JWT con RS256 (clave privada). payload debe incluir 'sub' (user_id)."""
    now = int(time.time())
    claims = {**payload, "iat": now, "exp": now + expiry_sec}
    private_key = _load_pem(private_key_pem_or_path)
    return jwt.encode(claims, private_key, algorithm=ALGORITHM_RS256)


def decode_access_token_rs256(token: str, public_key_pem_or_path: str) -> dict[str, Any]:
    """Valida y decodifica el token RS256 con la clave pública. Lanza jwt.InvalidTokenError si es inválido."""
    public_key = _load_pem(public_key_pem_or_path)
    return jwt.decode(token, public_key, algorithms=[ALGORITHM_RS256])
