"""Field-level encryption for account identifiers; key material is never persisted."""
from __future__ import annotations
import base64
import hashlib
import hmac
import os
import secrets
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

ENV_KEY = "SENSE_FIELD_ENCRYPTION_KEY"

class SensitiveFieldError(ValueError):
    pass

def generate_field_encryption_key() -> str:
    """Generate a 256-bit URL-safe key. Store it in a secret manager, never Git."""
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii").rstrip("=")

def _derive_keys() -> tuple[bytes, bytes]:
    encoded = os.getenv(ENV_KEY, "").strip()
    if not encoded:
        raise SensitiveFieldError(f"{ENV_KEY} is required before storing or revealing account identifiers.")
    try:
        raw = base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4))
    except Exception as exc:
        raise SensitiveFieldError(f"{ENV_KEY} must be a URL-safe base64 256-bit key.") from exc
    if len(raw) != 32:
        raise SensitiveFieldError(f"{ENV_KEY} must decode to exactly 32 bytes.")
    encryption_key = HKDF(
        algorithm=hashes.SHA256(), length=32, salt=b"M5mOsH-SENSE-v1",
        info=b"account-id-encryption",
    ).derive(raw)
    fingerprint_key = HKDF(
        algorithm=hashes.SHA256(), length=32, salt=b"M5mOsH-SENSE-v1",
        info=b"account-id-lookup-fingerprint",
    ).derive(raw)
    return encryption_key, fingerprint_key

def encrypt_identifier(value: str, event_id: str) -> dict[str, str]:
    if not isinstance(value, str) or not value or len(value) > 256:
        raise SensitiveFieldError("Account identifier must contain 1..256 characters.")
    encryption_key, fingerprint_key = _derive_keys()
    nonce = secrets.token_bytes(12)
    ciphertext = AESGCM(encryption_key).encrypt(nonce, value.encode("utf-8"), event_id.encode("utf-8"))
    packed = base64.urlsafe_b64encode(nonce + ciphertext).decode("ascii").rstrip("=")
    fingerprint = hmac.new(fingerprint_key, value.encode("utf-8"), hashlib.sha256).hexdigest()
    return {
        "ciphertext": packed,
        "fingerprint": fingerprint,
        "algorithm": "AES-256-GCM+HMAC-SHA256",
    }

def decrypt_identifier(ciphertext: str, event_id: str) -> str:
    if not isinstance(ciphertext, str) or not ciphertext:
        raise SensitiveFieldError("Encrypted account identifier is missing.")
    encryption_key, _ = _derive_keys()
    try:
        packed = base64.urlsafe_b64decode(ciphertext + "=" * (-len(ciphertext) % 4))
        if len(packed) < 29:
            raise SensitiveFieldError("Encrypted account identifier is malformed.")
        nonce, encrypted = packed[:12], packed[12:]
        value = AESGCM(encryption_key).decrypt(nonce, encrypted, event_id.encode("utf-8"))
        return value.decode("utf-8")
    except InvalidTag as exc:
        raise SensitiveFieldError("Identifier authentication failed; wrong key or modified ciphertext.") from exc
    except (ValueError, UnicodeError) as exc:
        raise SensitiveFieldError("Encrypted account identifier is invalid.") from exc
