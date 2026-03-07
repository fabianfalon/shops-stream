"""Hash y verificación de contraseñas con bcrypt (sin passlib). Bcrypt limita a 72 bytes."""
import bcrypt

_BCRYPT_MAX_BYTES = 72


def _truncate_to_72_bytes(value: str) -> bytes:
    """Bcrypt no acepta más de 72 bytes; truncamos para no fallar."""
    encoded = value.encode("utf-8")
    if len(encoded) <= _BCRYPT_MAX_BYTES:
        return encoded
    return encoded[:_BCRYPT_MAX_BYTES]


def hash_password(password: str) -> str:
    pw_bytes = _truncate_to_72_bytes(password)
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pw_bytes, salt).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    pw_bytes = _truncate_to_72_bytes(plain)
    return bcrypt.checkpw(pw_bytes, hashed.encode("utf-8"))
