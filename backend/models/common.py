# Ortak modeller - Common models
# Kupon, favori, yorum, abonelik için modeller

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum

class CouponType(str, Enum):
    """Kupon tipi - Coupon type"""
    PERCENTAGE = "percentage"
    FIXED = "fixed"

class CouponBase(BaseModel):
    """Temel kupon modeli - Base coupon model"""
    code: str = Field(..., min_length=3, max_length=50)
    type: CouponType
    value: float = Field(..., gt=0)
    start_date: datetime
    end_date: datetime
    usage_limit: Optional[int] = None  # None = sınırsız - unlimited
    usage_limit_per_user: int = 1
    is_active: bool = True

class CouponCreate(CouponBase):
    """Kupon oluşturma modeli - Coupon creation model"""
    pass

class CouponResponse(CouponBase):
    """Kupon yanıt modeli - Coupon response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    usage_count: int = 0
    created_at: datetime

class ReviewBase(BaseModel):
    """Temel yorum modeli - Base review model"""
    product_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class ReviewCreate(ReviewBase):
    """Yorum oluşturma modeli - Review creation model"""
    pass

class ReviewResponse(ReviewBase):
    """Yorum yanıt modeli - Review response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    user_id: str
    user_name: str
    created_at: datetime

class FavoriteResponse(BaseModel):
    """Favori yanıt modeli - Favorite response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    user_id: str
    product_id: str
    created_at: datetime

class SubscriptionPlanBase(BaseModel):
    """Abonelik planı modeli - Subscription plan model"""
    name: str
    description: str
    price_monthly: float
    price_yearly: float
    benefits: List[str]
    download_limit: Optional[int] = None  # None = sınırsız - unlimited
    discount_percentage: float = 0.0
    is_active: bool = True

class SubscriptionPlanCreate(SubscriptionPlanBase):
    """Abonelik planı oluşturma - Subscription plan creation"""
    pass

class SubscriptionPlanResponse(SubscriptionPlanBase):
    """Abonelik planı yanıt modeli - Subscription plan response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    created_at: datetime

class UserSubscriptionResponse(BaseModel):
    """Kullanıcı abonelik yanıt modeli - User subscription response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    user_id: str
    plan_id: str
    plan_name: str
    start_date: datetime
    end_date: datetime
    is_active: bool
    auto_renew: bool = False

class DownloadLogResponse(BaseModel):
    """İndirme kaydı yanıt modeli - Download log response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    user_id: str
    product_id: str
    product_title: str
    file_name: str
    downloaded_at: datetime
    ip_address: Optional[str] = None

class AbuseSettingBase(BaseModel):
    """İstismar ayarı modeli - Abuse setting model"""
    rule_name: str
    description: str
    points: int  # İstismar puanı - Abuse points
    action_threshold: int  # Bu puana ulaşınca aksiyon - Action when threshold reached
    action: str  # "warn", "limit", "ban"
    is_active: bool = True

class AbuseSettingCreate(AbuseSettingBase):
    """İstismar ayarı oluşturma - Abuse setting creation"""
    pass

class AbuseSettingResponse(AbuseSettingBase):
    """İstismar ayarı yanıt modeli - Abuse setting response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    created_at: datetime

class SEOMetaBase(BaseModel):
    """SEO meta modeli - SEO meta model"""
    entity_type: str  # "product", "category", "page"
    entity_id: str
    title: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[str] = None
    og_image: Optional[str] = None
    canonical_url: Optional[str] = None
    index: bool = True

class SEOMetaCreate(SEOMetaBase):
    """SEO meta oluşturma - SEO meta creation"""
    pass

class SEOMetaResponse(SEOMetaBase):
    """SEO meta yanıt modeli - SEO meta response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    created_at: datetime
    updated_at: datetime
