# Dosya yönetimi yardımcıları - File management utilities
# Güvenli dosya yükleme ve indirme

import os
import uuid
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from pathlib import Path
import mimetypes

# Dosya saklama dizini - File storage directory
UPLOAD_DIR = Path("/app/backend/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# İzin verilen dosya tipleri - Allowed file types
ALLOWED_PRODUCT_FILES = {".zip", ".rar", ".pdf", ".txt", ".stl", ".svg", ".ai", ".psd", ".sketch"}
ALLOWED_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

class FileHandler:
    """
    Dosya yönetimi sınıfı - File management class
    Güvenli yükleme, saklama ve indirme
    Secure upload, storage and download
    """
    
    @staticmethod
    def get_safe_filename(filename: str) -> str:
        """Güvenli dosya adı oluştur - Generate safe filename"""
        name, ext = os.path.splitext(filename)
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip()
        return f"{safe_name}_{uuid.uuid4().hex[:8]}{ext}"
    
    @staticmethod
    async def save_product_file(file_data: bytes, filename: str) -> Tuple[str, int]:
        """
        Ürün dosyasını kaydet - Save product file
        Returns: (file_path, file_size)
        """
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_PRODUCT_FILES:
            raise ValueError(f"File type {ext} not allowed")
        
        safe_name = FileHandler.get_safe_filename(filename)
        file_path = UPLOAD_DIR / "products" / safe_name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, "wb") as f:
            f.write(file_data)
        
        return str(file_path), len(file_data)
    
    @staticmethod
    async def save_image(file_data: bytes, filename: str) -> str:
        """
        Görsel kaydet - Save image
        Returns: image_url
        """
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_IMAGES:
            raise ValueError(f"Image type {ext} not allowed")
        
        safe_name = FileHandler.get_safe_filename(filename)
        file_path = UPLOAD_DIR / "images" / safe_name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, "wb") as f:
            f.write(file_data)
        
        # URL döndür - Return URL
        return f"/api/files/images/{safe_name}"
    
    @staticmethod
    def generate_download_token() -> str:
        """Tek kullanımlık indirme tokenı - Single-use download token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def get_file_info(file_path: str) -> dict:
        """Dosya bilgisi al - Get file info"""
        path = Path(file_path)
        if not path.exists():
            return None
        
        stat = path.stat()
        mime_type, _ = mimetypes.guess_type(str(path))
        
        return {
            "filename": path.name,
            "size": stat.st_size,
            "mime_type": mime_type or "application/octet-stream",
            "created_at": datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc)
        }

class DownloadTokenManager:
    """
    İndirme token yöneticisi - Download token manager
    Token'ları veritabanında saklar - Stores tokens in database
    """
    
    def __init__(self, db):
        self.db = db
        self.collection = db.download_tokens
    
    async def create_token(self, user_id: str, product_id: str, file_path: str, expires_minutes: int = 30) -> str:
        """Token oluştur - Create token"""
        token = FileHandler.generate_download_token()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
        
        await self.collection.insert_one({
            "token": token,
            "user_id": user_id,
            "product_id": product_id,
            "file_path": file_path,
            "expires_at": expires_at.isoformat(),
            "used": False,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        
        return token
    
    async def validate_and_use_token(self, token: str, user_id: str) -> Optional[str]:
        """
        Token doğrula ve kullan - Validate and use token
        Returns: file_path veya None
        """
        token_doc = await self.collection.find_one({"token": token, "used": False})
        
        if not token_doc:
            return None
        
        # Süre kontrolü - Check expiration
        expires_at = datetime.fromisoformat(token_doc["expires_at"])
        if datetime.now(timezone.utc) > expires_at:
            return None
        
        # Kullanıcı kontrolü - Check user
        if token_doc["user_id"] != user_id:
            return None
        
        # Token'u kullanıldı olarak işaretle - Mark token as used
        await self.collection.update_one(
            {"token": token},
            {"$set": {"used": True, "used_at": datetime.now(timezone.utc).isoformat()}}
        )
        
        return token_doc["file_path"]
