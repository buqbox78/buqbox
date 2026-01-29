# Kimlik doğrulama modelleri - Authentication models
# Kullanıcı, admin, 2FA için Pydantic modelleri

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    """Kullanıcı rolleri - User roles"""
    USER = "user"
    ADMIN = "admin"

class TwoFactorType(str, Enum):
    """2FA tipleri - 2FA types"""
    EMAIL = "email"
    TOTP = "totp"

class UserBase(BaseModel):
    """Temel kullanıcı modeli - Base user model"""
    email: EmailStr
    full_name: str
    is_active: bool = True
    is_banned: bool = False

class UserCreate(BaseModel):
    """Kullanıcı oluşturma modeli - User creation model"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str

class UserLogin(BaseModel):
    """Kullanıcı giriş modeli - User login model"""
    email: EmailStr
    password: str

class TwoFactorVerify(BaseModel):
    """2FA doğrulama modeli - 2FA verification model"""
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)

class UserResponse(UserBase):
    """Kullanıcı yanıt modeli - User response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    role: UserRole = UserRole.USER
    two_factor_enabled: bool = False
    created_at: datetime
    abuse_score: float = 0.0

class AdminResponse(UserBase):
    """Admin yanıt modeli - Admin response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    role: UserRole = UserRole.ADMIN
    two_factor_enabled: bool = True  # Admin için zorunlu - Mandatory for admin
    created_at: datetime

class TokenResponse(BaseModel):
    """Token yanıt modeli - Token response model"""
    access_token: str
    token_type: str = "bearer"
    requires_2fa: bool = False
    user: Optional[UserResponse] = None

class TwoFactorSetupResponse(BaseModel):
    """2FA kurulum yanıt modeli - 2FA setup response model"""
    secret: str
    qr_code: str  # Base64 encoded QR code
    backup_codes: List[str]
