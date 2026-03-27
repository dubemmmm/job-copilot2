"""
Encrypt/decrypt Gmail OAuth tokens for safe storage in the database.
Uses Fernet symmetric encryption.
"""
import os
import base64
from cryptography.fernet import Fernet
from config import TOKEN_ENCRYPTION_KEY


def _get_fernet() -> Fernet:
    key = TOKEN_ENCRYPTION_KEY
    if not key:
        # Auto-generate and warn — in production, set TOKEN_ENCRYPTION_KEY in .env
        key = Fernet.generate_key().decode()
        print(f"WARNING: No TOKEN_ENCRYPTION_KEY set. Generated temporary key: {key}")
        print("Set TOKEN_ENCRYPTION_KEY in .env for persistence across restarts.")
    else:
        # Ensure key is valid Fernet format (32 url-safe base64-encoded bytes)
        try:
            Fernet(key.encode() if isinstance(key, str) else key)
        except Exception:
            key = Fernet.generate_key().decode()
            print(f"WARNING: Invalid TOKEN_ENCRYPTION_KEY. Generated temporary key: {key}")
    return Fernet(key.encode() if isinstance(key, str) else key)


def encrypt_token(token_json: str) -> str:
    """Encrypt a token JSON string for database storage."""
    f = _get_fernet()
    return f.encrypt(token_json.encode()).decode()


def decrypt_token(encrypted: str) -> str:
    """Decrypt a stored token back to JSON string."""
    f = _get_fernet()
    return f.decrypt(encrypted.encode()).decode()
