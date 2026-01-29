# Kimlik doğrulama servisi - Authentication service
# Kullanıcı kaydı, giriş, 2FA yönetimi

from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
import uuid
from models.auth import (
    UserCreate, UserLogin, UserResponse, AdminResponse, 
    TwoFactorVerify, UserRole, TwoFactorType, TokenResponse
)
from utils.auth import (
    hash_password, verify_password, create_access_token,
    generate_2fa_secret, generate_2fa_qr_code, verify_2fa_code,
    generate_email_2fa_code, generate_backup_codes
)
from utils.email import email_service
import logging

logger = logging.getLogger(__name__)

class AuthService:
    """
    Kimlik doğrulama servisi - Authentication service
    Kullanıcı yönetimi ve 2FA işlemleri
    User management and 2FA operations
    """
    
    def __init__(self, db):
        self.db = db
        self.users_collection = db.users
        self.admins_collection = db.admins
        self.two_factor_collection = db.two_factor_auth
    
    async def register_user(self, user_data: UserCreate) -> UserResponse:
        """
        Yeni kullanıcı kaydı - Register new user
        """
        # Email kontrolü - Check if email exists
        existing = await self.users_collection.find_one({"email": user_data.email})
        if existing:
            raise ValueError("Email already registered")
        
        # Kullanıcı oluştur - Create user
        user_doc = {
            "id": str(uuid.uuid4()),
            "email": user_data.email,
            "password_hash": hash_password(user_data.password),
            "full_name": user_data.full_name,
            "role": UserRole.USER,
            "is_active": True,
            "is_banned": False,
            "two_factor_enabled": False,
            "abuse_score": 0.0,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        
        await self.users_collection.insert_one(user_doc)
        
        return UserResponse(**user_doc)
    
    async def login_user(self, login_data: UserLogin) -> TokenResponse:
        """
        Kullanıcı girişi - User login
        2FA varsa token dönmez, 2FA gerektiğini belirtir
        If 2FA enabled, doesn't return token, indicates 2FA required
        """
        # Kullanıcıyı bul - Find user
        user = await self.users_collection.find_one({"email": login_data.email})
        if not user:
            raise ValueError("Invalid email or password")
        
        # Şifre kontrolü - Verify password
        if not verify_password(login_data.password, user["password_hash"]):
            raise ValueError("Invalid email or password")
        
        # Ban kontrolü - Check if banned
        if user.get("is_banned", False):
            raise ValueError("Account has been banned")
        
        # Aktif mi kontrolü - Check if active
        if not user.get("is_active", True):
            raise ValueError("Account is not active")
        
        # 2FA kontrolü - Check 2FA
        if user.get("two_factor_enabled", False):
            # 2FA kodu gönder - Send 2FA code
            await self._send_2fa_code(user["email"], user["id"])
            
            return TokenResponse(
                access_token="",
                requires_2fa=True
            )
        
        # Token oluştur - Create token
        token = create_access_token({
            "sub": user["id"],
            "email": user["email"],
            "role": user["role"]
        })
        
        return TokenResponse(
            access_token=token,
            user=UserResponse(**user)
        )
    
    async def verify_2fa_and_login(self, verify_data: TwoFactorVerify) -> TokenResponse:
        """
        2FA kodunu doğrula ve giriş yap - Verify 2FA code and login
        """
        # Kullanıcıyı bul - Find user
        user = await self.users_collection.find_one({"email": verify_data.email})
        if not user:
            raise ValueError("User not found")
        
        # 2FA kaydını bul - Find 2FA record
        two_fa = await self.two_factor_collection.find_one({
            "user_id": user["id"],
            "type": TwoFactorType.EMAIL,
            "code": verify_data.code,
            "used": False
        })
        
        if not two_fa:
            raise ValueError("Invalid or expired code")
        
        # Süre kontrolü - Check expiration (10 minutes)
        created_at = datetime.fromisoformat(two_fa["created_at"])
        if datetime.now(timezone.utc) - created_at > timedelta(minutes=10):
            raise ValueError("Code has expired")
        
        # Kodu kullanıldı olarak işaretle - Mark code as used
        await self.two_factor_collection.update_one(
            {"_id": two_fa["_id"]},
            {"$set": {"used": True, "used_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        # Token oluştur - Create token
        token = create_access_token({
            "sub": user["id"],
            "email": user["email"],
            "role": user["role"]
        })
        
        return TokenResponse(
            access_token=token,
            user=UserResponse(**user)
        )
    
    async def _send_2fa_code(self, email: str, user_id: str) -> bool:
        """
        2FA kodu gönder - Send 2FA code
        """
        # Kod oluştur - Generate code
        code = generate_email_2fa_code()
        
        # Veritabanına kaydet - Save to database
        await self.two_factor_collection.insert_one({
            "user_id": user_id,
            "type": TwoFactorType.EMAIL,
            "code": code,
            "used": False,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        
        # Email gönder - Send email
        await email_service.send_2fa_code(email, code)
        
        return True
    
    async def enable_2fa(self, user_id: str) -> dict:
        """
        2FA'yi etkinleştir - Enable 2FA
        """
        user = await self.users_collection.find_one({"id": user_id})
        if not user:
            raise ValueError("User not found")
        
        # 2FA aktif mi kontrol - Check if already enabled
        if user.get("two_factor_enabled", False):
            raise ValueError("2FA already enabled")
        
        # 2FA'yi etkinleştir - Enable 2FA
        await self.users_collection.update_one(
            {"id": user_id},
            {"$set": {"two_factor_enabled": True}}
        )
        
        return {"message": "2FA enabled successfully"}
    
    async def disable_2fa(self, user_id: str) -> dict:
        """
        2FA'yi devre dışı bırak - Disable 2FA
        NOT: Admin için devre dışı bırakılamaz!
        NOTE: Cannot be disabled for admin!
        """
        user = await self.users_collection.find_one({"id": user_id})
        if not user:
            raise ValueError("User not found")
        
        # Admin kontrolü - Check if admin
        if user.get("role") == UserRole.ADMIN:
            raise ValueError("2FA cannot be disabled for admin accounts")
        
        # 2FA'yi devre dışı bırak - Disable 2FA
        await self.users_collection.update_one(
            {"id": user_id},
            {"$set": {"two_factor_enabled": False}}
        )
        
        return {"message": "2FA disabled successfully"}
    
    async def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """ID ile kullanıcı getir - Get user by ID"""
        user = await self.users_collection.find_one({"id": user_id})
        if user:
            return UserResponse(**user)
        return None
    
    async def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """Email ile kullanıcı getir - Get user by email"""
        user = await self.users_collection.find_one({"email": email})
        if user:
            return UserResponse(**user)
        return None
