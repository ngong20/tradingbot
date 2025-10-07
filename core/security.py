"""
Security utilities for API key encryption, authentication, etc.
"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import base64

from config.settings import settings


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_encryption_key() -> bytes:
    """
    Get or generate encryption key from settings.
    In production, use a proper key management system.
    """
    # Derive a key from the settings encryption key
    kdf = PBKDF2(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b'cryptoai_salt',  # In production, use random salt per key
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(
        kdf.derive(settings.encryption_key.encode())
    )
    return key


# Encryption instance
cipher_suite = Fernet(get_encryption_key())


def encrypt_api_key(api_key: str) -> str:
    """Encrypt API key for storage."""
    return cipher_suite.encrypt(api_key.encode()).decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """Decrypt API key from storage."""
    return cipher_suite.decrypt(encrypted_key.encode()).decode()


def hash_password(password: str) -> str:
    """Hash a password for storage."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token.
    
    Args:
        data: Data to encode in token
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and verify JWT token.
    
    Args:
        token: JWT token to decode
        
    Returns:
        Decoded token data or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        return None


def generate_api_key() -> str:
    """Generate a random API key for users."""
    return Fernet.generate_key().decode()


def sanitize_log_message(message: str, sensitive_patterns: list = None) -> str:
    """
    Remove sensitive information from log messages.
    
    Args:
        message: Log message to sanitize
        sensitive_patterns: Patterns to redact (API keys, secrets, etc.)
        
    Returns:
        Sanitized message
    """
    if sensitive_patterns is None:
        sensitive_patterns = [
            'api_key', 'api_secret', 'password', 'token',
            'passphrase', 'secret', 'private_key'
        ]
    
    sanitized = message
    for pattern in sensitive_patterns:
        if pattern.lower() in message.lower():
            # Redact the value after the pattern
            import re
            sanitized = re.sub(
                f"{pattern}['\"]?\\s*[:=]\\s*['\"]?[^'\"\\s,}}]+",
                f"{pattern}=***REDACTED***",
                sanitized,
                flags=re.IGNORECASE
            )
    
    return sanitized

