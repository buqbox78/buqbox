# Kimlik doğrulama yardımcıları - Authentication utilities
# JWT token, şifreleme, 2FA işlemleri

import os
import jwt
import bcrypt
import pyotp
import qrcode
import io
import base64
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from passlib.context import CryptContext

# Şifre hashleme - Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

def hash_password(password: str) -> str:
    """Şifreyi hashle - Hash password"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Şifreyi doğrula - Verify password"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """JWT token oluştur - Create JWT token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """JWT token çöz - Decode JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.JWTError:
        return None

def generate_2fa_secret() -> str:
    """2FA secret oluştur - Generate 2FA secret"""
    return pyotp.random_base32()

def generate_2fa_qr_code(secret: str, email: str) -> str:
    """2FA QR kodu oluştur - Generate 2FA QR code"""
    totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=email,
        issuer_name="Digital Marketplace"
    )
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(totp_uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return base64.b64encode(buffer.getvalue()).decode()

def verify_2fa_code(secret: str, code: str) -> bool:
    """2FA kodu doğrula - Verify 2FA code"""
    totp = pyotp.TOTP(secret)
    return totp.verify(code, valid_window=1)

def generate_email_2fa_code() -> str:
    """Email için 6 haneli kod oluştur - Generate 6-digit code for email"""
    import random
    return str(random.randint(100000, 999999))

def generate_backup_codes(count: int = 10) -> list:
    """Yedek kodlar oluştur - Generate backup codes"""
    import random
    import string
    codes = []
    for _ in range(count):
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        codes.append(f"{code[:4]}-{code[4:]}")
    return codes
