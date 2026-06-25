import base64
from app.config import get_settings


def encrypt_secret(value: str) -> str:
    salt = get_settings().jwt_secret.encode()
    raw = value.encode()
    return base64.urlsafe_b64encode(bytes(b ^ salt[i % len(salt)] for i, b in enumerate(raw))).decode()


def decrypt_secret(value: str) -> str:
    salt = get_settings().jwt_secret.encode()
    raw = base64.urlsafe_b64decode(value.encode())
    return bytes(b ^ salt[i % len(salt)] for i, b in enumerate(raw)).decode()
