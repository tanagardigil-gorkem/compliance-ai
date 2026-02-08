import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from app.core.config import settings


def _derive_key(encryption_key: str) -> bytes:
    """Derive a Fernet-compatible key from the configured encryption key."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"compliance-automation-salt",
        iterations=480000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(encryption_key.encode()))
    return key


_fernet = Fernet(_derive_key(settings.ENCRYPTION_KEY))


def encrypt_value(plaintext: str) -> str:
    """Encrypt a string value and return base64-encoded ciphertext."""
    return _fernet.encrypt(plaintext.encode()).decode()


def decrypt_value(ciphertext: str) -> str:
    """Decrypt a base64-encoded ciphertext and return the plaintext."""
    return _fernet.decrypt(ciphertext.encode()).decode()


def encrypt_dict(data: dict) -> dict:
    """Encrypt all string values in a dictionary (shallow)."""
    encrypted = {}
    for key, value in data.items():
        if isinstance(value, str):
            encrypted[key] = encrypt_value(value)
        else:
            encrypted[key] = value
    return encrypted


def decrypt_dict(data: dict) -> dict:
    """Decrypt all string values in a dictionary (shallow)."""
    decrypted = {}
    for key, value in data.items():
        if isinstance(value, str):
            try:
                decrypted[key] = decrypt_value(value)
            except Exception:
                decrypted[key] = value
        else:
            decrypted[key] = value
    return decrypted
