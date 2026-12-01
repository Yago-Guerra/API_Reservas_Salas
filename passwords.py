"""Hash de senha para armazenamento seguro das contas cadastradas."""

import base64
import binascii
import hashlib
import hmac
import secrets


PBKDF2_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${_encode(salt)}${_encode(digest)}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Confere se a senha ta no hash guardado no banco."""
    try:
        algoritmo, iteracoes, salt, digest = stored_hash.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        iteracoes = int(iteracoes)
        salt_bytes = _decode(salt)
        esperado = _decode(digest)
    except (ValueError, binascii.Error):
        return False
    calculado = hashlib.pbkdf2_hmac("sha256", password.encode(), salt_bytes, iteracoes)
    return hmac.compare_digest(calculado, esperado)


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def _decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))