# Sipariş modelleri - Order models
# Siparişler, ödeme, indirim için modeller

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class OrderStatus(str, Enum):
    """Sipariş durumu - Order status"""
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"
    EXPIRED = "expired"

class PaymentStatus(str, Enum):
    """Ödeme durumu - Payment status"""
    INITIATED = "initiated"
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentProvider(str, Enum):
    """Ödeme sağlayıcıları - Payment providers"""
    STRIPE = "stripe"
    PAYSTACK = "paystack"
    GENERIC = "generic"
    DEMO = "demo"

class OrderItemBase(BaseModel):
    """Sipariş kalemi modeli - Order item model"""
    product_id: str
    product_title: str
    license_id: str
    license_name: str
    license_snapshot: Dict[str, Any]  # Lisans detayları snapshot - License details snapshot
    price: float
    quantity: int = 1

class OrderBase(BaseModel):
    """Temel sipariş modeli - Base order model"""
    user_id: str
    items: List[OrderItemBase]
    subtotal: float
    discount: float = 0.0
    tax: float = 0.0
    total: float
    coupon_code: Optional[str] = None

class OrderCreate(BaseModel):
    """Sipariş oluşturma modeli - Order creation model"""
    items: List[Dict[str, str]]  # [{"product_id": "...", "license_id": "..."}]
    coupon_code: Optional[str] = None

class CheckoutRequest(BaseModel):
    """Ödeme başlatma modeli - Checkout initiation model"""
    order_id: str
    payment_provider: PaymentProvider
    success_url: str
    cancel_url: str

class OrderResponse(OrderBase):
    """Sipariş yanıt modeli - Order response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    order_number: str
    status: OrderStatus
    payment_provider: Optional[PaymentProvider] = None
    created_at: datetime
    updated_at: datetime

class PaymentProviderConfig(BaseModel):
    """Ödeme sağlayıcı yapılandırması - Payment provider configuration"""
    provider: PaymentProvider
    is_enabled: bool = True
    is_test_mode: bool = True
    api_key: Optional[str] = None
    secret_key: Optional[str] = None
    webhook_secret: Optional[str] = None
    public_key: Optional[str] = None

class PaymentProviderResponse(PaymentProviderConfig):
    """Ödeme sağlayıcı yanıt modeli - Payment provider response"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    # API anahtarları güvenlik için gizlenir - API keys hidden for security
    api_key: Optional[str] = "***"
    secret_key: Optional[str] = "***"
    webhook_secret: Optional[str] = "***"
