# Ürün modelleri - Product models
# Dijital ürünler, kategoriler, lisanslar için modeller

from pydantic import BaseModel, Field, ConfigDict, HttpUrl
from typing import Optional, List
from datetime import datetime
from enum import Enum

class ProductStatus(str, Enum):
    """Ürün durumu - Product status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SCHEDULED = "scheduled"

class LicenseType(str, Enum):
    """Lisans tipleri - License types"""
    PERSONAL = "personal"
    COMMERCIAL = "commercial"
    EXTENDED = "extended"

class CategoryBase(BaseModel):
    """Temel kategori modeli - Base category model"""
    name: str
    slug: str
    description: Optional[str] = None
    parent_id: Optional[str] = None  # Sınırsız derinlik için - For unlimited depth
    is_active: bool = True
    show_on_homepage: bool = True
    order: int = 0

class CategoryCreate(CategoryBase):
    """Kategori oluşturma modeli - Category creation model"""
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    seo_keywords: Optional[str] = None

class CategoryResponse(CategoryBase):
    """Kategori yanıt modeli - Category response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    created_at: datetime
    product_count: int = 0
    children: List['CategoryResponse'] = []

class LicenseBase(BaseModel):
    """Temel lisans modeli - Base license model"""
    name: str
    type: LicenseType
    description: str
    features: List[str]
    is_active: bool = True

class LicenseCreate(LicenseBase):
    """Lisans oluşturma modeli - License creation model"""
    pass

class LicenseResponse(LicenseBase):
    """Lisans yanıt modeli - License response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    created_at: datetime

class ProductLicense(BaseModel):
    """Ürün lisans fiyatlandırması - Product license pricing"""
    license_id: str
    price: float = Field(..., gt=0)
    is_available: bool = True

class ProductImage(BaseModel):
    """Ürün görseli - Product image"""
    url: str
    order: int = 0
    is_featured: bool = False

class ProductFile(BaseModel):
    """Ürün dijital dosyası - Product digital file"""
    filename: str
    file_path: str  # Güvenli saklama yolu - Secure storage path
    file_size: int  # bytes
    file_type: str  # zip, rar, pdf, stl, svg
    version: str = "1.0"
    is_active: bool = True

class DiscountType(str, Enum):
    """İndirim tipi - Discount type"""
    PERCENTAGE = "percentage"
    FIXED = "fixed"

class ProductDiscount(BaseModel):
    """Ürün indirimi - Product discount"""
    enabled: bool = False
    type: DiscountType = DiscountType.PERCENTAGE
    value: float = 0.0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class ProductBase(BaseModel):
    """Temel ürün modeli - Base product model"""
    title: str
    slug: str
    description: str
    sku: Optional[str] = None
    category_id: str
    tags: List[str] = []
    is_active: bool = True
    publish_at: Optional[datetime] = None  # Zamanlı yayın - Scheduled publishing
    discount: Optional[ProductDiscount] = None

class ProductCreate(ProductBase):
    """Ürün oluşturma modeli - Product creation model"""
    images: List[ProductImage] = []
    files: List[ProductFile] = []
    licenses: List[ProductLicense] = []
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    seo_keywords: Optional[str] = None

class ProductUpdate(BaseModel):
    """Ürün güncelleme modeli - Product update model"""
    title: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[str] = None
    tags: Optional[List[str]] = None
    is_active: Optional[bool] = None
    publish_at: Optional[datetime] = None
    images: Optional[List[ProductImage]] = None
    files: Optional[List[ProductFile]] = None
    licenses: Optional[List[ProductLicense]] = None

class ProductResponse(ProductBase):
    """Ürün yanıt modeli - Product response model"""
    model_config = ConfigDict(extra="ignore")
    
    id: str
    images: List[ProductImage]
    files: List[ProductFile]
    licenses: List[ProductLicense]
    average_rating: float = 0.0
    review_count: int = 0
    favorite_count: int = 0
    download_count: int = 0
    created_at: datetime
    updated_at: datetime
    status: ProductStatus

class ProductListResponse(BaseModel):
    """Ürün listesi yanıt modeli - Product list response model"""
    products: List[ProductResponse]
    total: int
    page: int
    page_size: int
