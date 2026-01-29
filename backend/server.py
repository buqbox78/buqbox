# Ana FastAPI uygulamas\u0131 - Main FastAPI application
# Dijital marketplace backend servisi
# Digital marketplace backend service

from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header, Request, Response, UploadFile, File
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
import os
import logging
from datetime import datetime, timezone
from typing import Optional, List
import uuid

# Modeller - Models
from models.auth import UserCreate, UserLogin, UserResponse, TokenResponse, TwoFactorVerify
from models.product import (
    ProductCreate, ProductResponse, ProductUpdate, ProductListResponse,
    CategoryCreate, CategoryResponse, LicenseCreate, LicenseResponse
)
from models.order import OrderCreate, OrderResponse, CheckoutRequest, PaymentProviderConfig
from models.common import (
    CouponCreate, CouponResponse, ReviewCreate, ReviewResponse,
    SubscriptionPlanCreate, SubscriptionPlanResponse, AbuseSettingCreate, AbuseSettingResponse
)

# Servisler - Services
from services.auth_service import AuthService
from utils.auth import decode_access_token
from utils.email import email_service
from utils.file_handler import FileHandler, DownloadTokenManager
from payment_providers.factory import PaymentProviderFactory

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB ba\u011flant\u0131s\u0131 - MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# FastAPI uygulamas\u0131 - FastAPI application
app = FastAPI(title="Digital Marketplace API")
api_router = APIRouter(prefix="/api")

# Logging yap\u0131land\u0131rmas\u0131 - Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# CORS yap\u0131land\u0131rmas\u0131 - CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# YARDIMCI FONKS\u0130YONLAR - HELPER FUNCTIONS
# ============================================

async def get_current_user(authorization: Optional[str] = Header(None)) -> dict:
    """
    Mevcut kullan\u0131c\u0131y\u0131 token'dan al - Get current user from token
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return payload

async def get_current_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Admin yetki kontrol\u00fc - Admin authorization check
    """
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ============================================
# AUTH ENDPOINTS
# ============================================

@api_router.post("/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    """Kullan\u0131c\u0131 kayd\u0131 - User registration"""
    try:
        auth_service = AuthService(db)
        user = await auth_service.register_user(user_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(login_data: UserLogin):
    """Kullan\u0131c\u0131 giri\u015fi - User login"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.login_user(login_data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/auth/verify-2fa", response_model=TokenResponse)
async def verify_2fa(verify_data: TwoFactorVerify):
    """2FA do\u011frulama - 2FA verification"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.verify_2fa_and_login(verify_data)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Mevcut kullan\u0131c\u0131 bilgisi - Current user info"""
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(current_user["sub"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@api_router.post("/auth/enable-2fa")
async def enable_2fa(current_user: dict = Depends(get_current_user)):
    """2FA etkinle\u015ftir - Enable 2FA"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.enable_2fa(current_user["sub"])
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============================================
# HOMEPAGE ENDPOINTS
# ============================================

@api_router.get("/homepage/featured", response_model=List[ProductResponse])
async def get_featured_products(limit: int = 8):
    """
    Öne çıkan ürünler - Featured products
    En yüksek rating ve favori sayısına göre - Based on highest rating and favorites
    """
    products = await db.products.find(
        {"is_active": True},
        {"_id": 0}
    ).sort([("average_rating", -1), ("favorite_count", -1)]).limit(limit).to_list(limit)
    
    return [ProductResponse(**p) for p in products]

@api_router.get("/homepage/top-rated", response_model=List[ProductResponse])
async def get_top_rated_products(limit: int = 8):
    """
    En yüksek puanlı ürünler - Top rated products
    """
    products = await db.products.find(
        {"is_active": True, "average_rating": {"$gte": 4.0}},
        {"_id": 0}
    ).sort([("average_rating", -1), ("review_count", -1)]).limit(limit).to_list(limit)
    
    return [ProductResponse(**p) for p in products]

@api_router.get("/homepage/new-releases", response_model=List[ProductResponse])
async def get_new_releases(limit: int = 8):
    """
    Yeni çıkanlar - New releases
    """
    products = await db.products.find(
        {"is_active": True},
        {"_id": 0}
    ).sort([("created_at", -1)]).limit(limit).to_list(limit)
    
    return [ProductResponse(**p) for p in products]

@api_router.get("/homepage/most-favorited", response_model=List[ProductResponse])
async def get_most_favorited(limit: int = 8):
    """
    En çok favorilenen ürünler - Most favorited products
    """
    products = await db.products.find(
        {"is_active": True},
        {"_id": 0}
    ).sort([("favorite_count", -1)]).limit(limit).to_list(limit)
    
    return [ProductResponse(**p) for p in products]

@api_router.get("/homepage/category/{category_id}", response_model=List[ProductResponse])
async def get_category_products(category_id: str, limit: int = 4):
    """
    Kategoriye göre ürünler - Products by category
    Her kategori için 4 ürün - 4 products per category
    """
    products = await db.products.find(
        {"is_active": True, "category_id": category_id},
        {"_id": 0}
    ).sort([("average_rating", -1)]).limit(limit).to_list(limit)
    
    return [ProductResponse(**p) for p in products]

# ============================================
# PRODUCT ENDPOINTS
# ============================================

@api_router.get("/products", response_model=ProductListResponse)
async def get_products(
    page: int = 1,
    page_size: int = 12,
    category_id: Optional[str] = None,
    search: Optional[str] = None
):
    """
    \u00dcr\u00fcn listesi - Product list
    Aktif ve yay\u0131nlanm\u0131\u015f \u00fcr\u00fcnler - Active and published products only
    """
    query = {"is_active": True}
    
    # Yay\u0131n tarihi kontrol\u00fc - Check publish date
    query["$or"] = [
        {"publish_at": None},
        {"publish_at": {"$lte": datetime.now(timezone.utc).isoformat()}}
    ]
    
    if category_id:
        query["category_id"] = category_id
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}},
            {"tags": {"$in": [search]}}
        ]
    
    total = await db.products.count_documents(query)
    
    products = await db.products.find(query, {"_id": 0}) \
        .skip((page - 1) * page_size) \
        .limit(page_size) \
        .to_list(page_size)
    
    return ProductListResponse(
        products=[ProductResponse(**p) for p in products],
        total=total,
        page=page,
        page_size=page_size
    )

@api_router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    """\u00dcr\u00fcn detay - Product detail"""
    product = await db.products.find_one({"id": product_id}, {"_id": 0})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse(**product)

@api_router.post("/admin/products", response_model=ProductResponse)
async def create_product(
    product_data: ProductCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """
    \u00dcr\u00fcn olu\u015ftur - Create product (Admin only)
    """
    product_doc = product_data.model_dump()
    product_doc["id"] = str(uuid.uuid4())
    product_doc["created_at"] = datetime.now(timezone.utc).isoformat()
    product_doc["updated_at"] = datetime.now(timezone.utc).isoformat()
    product_doc["average_rating"] = 0.0
    product_doc["review_count"] = 0
    product_doc["favorite_count"] = 0
    product_doc["download_count"] = 0
    
    # Durum belirle - Determine status
    if product_doc.get("publish_at"):
        publish_at = datetime.fromisoformat(product_doc["publish_at"])
        if publish_at > datetime.now(timezone.utc):
            product_doc["status"] = "scheduled"
        else:
            product_doc["status"] = "active" if product_doc["is_active"] else "inactive"
    else:
        product_doc["status"] = "active" if product_doc["is_active"] else "inactive"
    
    await db.products.insert_one(product_doc)
    
    return ProductResponse(**product_doc)

@api_router.put("/admin/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product_data: ProductUpdate,
    current_admin: dict = Depends(get_current_admin)
):
    """\u00dcr\u00fcn g\u00fcncelle - Update product (Admin only)"""
    product = await db.products.find_one({"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_data.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.products.update_one(
        {"id": product_id},
        {"$set": update_data}
    )
    
    updated_product = await db.products.find_one({"id": product_id}, {"_id": 0})
    return ProductResponse(**updated_product)

# ============================================
# CATEGORY ENDPOINTS
# ============================================

@api_router.get("/categories", response_model=List[CategoryResponse])
async def get_categories():
    """Kategori listesi - Category list"""
    categories = await db.categories.find({"is_active": True}, {"_id": 0}).to_list(1000)
    return [CategoryResponse(**c) for c in categories]

@api_router.post("/admin/categories", response_model=CategoryResponse)
async def create_category(
    category_data: CategoryCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """Kategori olu\u015ftur - Create category (Admin only)"""
    category_doc = category_data.model_dump()
    category_doc["id"] = str(uuid.uuid4())
    category_doc["created_at"] = datetime.now(timezone.utc).isoformat()
    category_doc["product_count"] = 0
    category_doc["children"] = []
    
    await db.categories.insert_one(category_doc)
    return CategoryResponse(**category_doc)

# ============================================
# LICENSE ENDPOINTS
# ============================================

@api_router.get("/licenses", response_model=List[LicenseResponse])
async def get_licenses():
    """Lisans listesi - License list"""
    licenses = await db.licenses.find({"is_active": True}, {"_id": 0}).to_list(100)
    return [LicenseResponse(**lic) for lic in licenses]

@api_router.post("/admin/licenses", response_model=LicenseResponse)
async def create_license(
    license_data: LicenseCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """Lisans olu\u015ftur - Create license (Admin only)"""
    license_doc = license_data.model_dump()
    license_doc["id"] = str(uuid.uuid4())
    license_doc["created_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.licenses.insert_one(license_doc)
    return LicenseResponse(**license_doc)

# ============================================
# ORDER & PAYMENT ENDPOINTS
# ============================================

@api_router.post("/orders", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Sipari\u015f olu\u015ftur - Create order
    \u00d6demeden \u00f6nce sipari\u015f kayd\u0131 yap\u0131l\u0131r - Order recorded before payment
    """
    # \u00dcr\u00fcnleri ve lisanslar\u0131 kontrol et - Verify products and licenses
    items = []
    subtotal = 0.0
    
    for item_data in order_data.items:
        product = await db.products.find_one({"id": item_data["product_id"]})
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item_data['product_id']} not found")
        
        # Lisans fiyat\u0131n\u0131 bul - Find license price
        license_price = next(
            (l for l in product["licenses"] if l["license_id"] == item_data["license_id"]),
            None
        )
        if not license_price:
            raise HTTPException(status_code=400, detail="License not found")
        
        # Lisans bilgilerini al - Get license details
        license_info = await db.licenses.find_one({"id": item_data["license_id"]})
        
        items.append({
            "product_id": product["id"],
            "product_title": product["title"],
            "license_id": item_data["license_id"],
            "license_name": license_info["name"] if license_info else "Unknown",
            "license_snapshot": license_info if license_info else {},
            "price": license_price["price"],
            "quantity": 1
        })
        subtotal += license_price["price"]
    
    # Kupon kontrol\u00fc - Check coupon
    discount = 0.0
    if order_data.coupon_code:
        coupon = await db.coupons.find_one({
            "code": order_data.coupon_code,
            "is_active": True
        })
        if coupon:
            # Kupon ge\u00e7erlili\u011fi - Validate coupon
            now = datetime.now(timezone.utc)
            start_date = datetime.fromisoformat(coupon["start_date"])
            end_date = datetime.fromisoformat(coupon["end_date"])
            
            if start_date <= now <= end_date:
                if coupon["type"] == "percentage":
                    discount = subtotal * (coupon["value"] / 100)
                else:
                    discount = coupon["value"]
    
    # Vergi hesapla - Calculate tax
    tax_rate = 0.0  # Admin panelden ayarlanacak - Will be set from admin panel
    tax = (subtotal - discount) * tax_rate
    
    total = subtotal - discount + tax
    
    # Sipari\u015f olu\u015ftur - Create order
    order_doc = {
        "id": str(uuid.uuid4()),
        "order_number": f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}",
        "user_id": current_user["sub"],
        "items": items,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "coupon_code": order_data.coupon_code,
        "status": "pending",
        "payment_provider": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.orders.insert_one(order_doc)
    
    return OrderResponse(**order_doc)

@api_router.post("/checkout", response_model=dict)
async def checkout(
    checkout_data: CheckoutRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    \u00d6deme ba\u015flat - Initiate payment
    \u00d6deme sa\u011flay\u0131c\u0131s\u0131na y\u00f6nlendir - Redirect to payment provider
    """
    # Sipari\u015fi bul - Find order
    order = await db.orders.find_one({"id": checkout_data.order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Kullan\u0131c\u0131 kontrol\u00fc - Verify user
    if order["user_id"] != current_user["sub"]:
        raise HTTPException(status_code=403, detail="Not your order")
    
    # Payment provider al - Get payment provider
    try:
        provider = await PaymentProviderFactory.get_enabled_provider(
            db,
            checkout_data.payment_provider
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # \u00d6deme olu\u015ftur - Create payment
    try:
        payment_result = await provider.create_payment(
            amount=order["total"],
            currency="usd",
            metadata={
                "order_id": order["id"],
                "user_id": current_user["sub"],
                "success_url": checkout_data.success_url,
                "cancel_url": checkout_data.cancel_url,
                "webhook_url": f"{os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')}/api/webhook/stripe"
            }
        )
        
        # Payment kayd\u0131 olu\u015ftur - Create payment record
        payment_doc = {
            "id": str(uuid.uuid4()),
            "order_id": order["id"],
            "user_id": current_user["sub"],
            "provider": checkout_data.payment_provider,
            "payment_id": payment_result["payment_id"],
            "session_id": payment_result["session_id"],
            "amount": order["total"],
            "currency": "usd",
            "status": "initiated",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.payments.insert_one(payment_doc)
        
        # Sipari\u015fi g\u00fcncelle - Update order
        await db.orders.update_one(
            {"id": order["id"]},
            {"$set": {"payment_provider": checkout_data.payment_provider}}
        )
        
        return payment_result
    
    except Exception as e:
        logger.error(f"Payment creation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Payment creation failed: {str(e)}")

@api_router.get("/checkout/status/{session_id}")
async def check_payment_status(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    \u00d6deme durumunu kontrol et - Check payment status
    Frontend polling i\u00e7in - For frontend polling
    """
    # Payment kayd\u0131n\u0131 bul - Find payment record
    payment = await db.payments.find_one({"session_id": session_id})
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # E\u011fer zaten tamamlanm\u0131\u015fsa - If already completed
    if payment["status"] == "completed":
        return {
            "status": "completed",
            "payment_status": "paid",
            "order_id": payment["order_id"]
        }
    
    # Provider'dan durum al - Get status from provider
    try:
        provider = await PaymentProviderFactory.get_enabled_provider(db, payment["provider"])
        status_result = await provider.verify_payment(payment["payment_id"])
        
        # E\u011fer \u00f6deme ba\u015far\u0131l\u0131ysa - If payment successful
        if status_result["status"] == "completed":
            # Payment'i g\u00fcncelle - Update payment
            await db.payments.update_one(
                {"session_id": session_id},
                {"$set": {"status": "completed", "updated_at": datetime.now(timezone.utc).isoformat()}}
            )
            
            # Sipari\u015fi g\u00fcncelle - Update order
            await db.orders.update_one(
                {"id": payment["order_id"]},
                {"$set": {"status": "paid", "updated_at": datetime.now(timezone.utc).isoformat()}}
            )
            
            # Email g\u00f6nder - Send email
            order = await db.orders.find_one({"id": payment["order_id"]})
            user = await db.users.find_one({"id": current_user["sub"]})
            if order and user:
                await email_service.send_order_confirmation(
                    user["email"],
                    order["order_number"],
                    order["total"],
                    order["items"]
                )
        
        return status_result
    
    except Exception as e:
        logger.error(f"Payment status check error: {str(e)}")
        return {"status": "error", "message": str(e)}

# ============================================
# DOWNLOAD ENDPOINTS
# ============================================

@api_router.get("/downloads")
async def get_user_downloads(current_user: dict = Depends(get_current_user)):
    """
    Kullan\u0131c\u0131n\u0131n indirilebilir dosyalar\u0131 - User's downloadable files
    Sadece \u00f6denmi\u015f sipari\u015fler - Only paid orders
    """
    # \u00d6denmi\u015f sipari\u015fleri bul - Find paid orders
    orders = await db.orders.find({
        "user_id": current_user["sub"],
        "status": "paid"
    }, {"_id": 0}).to_list(1000)
    
    downloads = []
    for order in orders:
        for item in order["items"]:
            # \u00dcr\u00fcn\u00fc bul - Find product
            product = await db.products.find_one({"id": item["product_id"]})
            if product:
                downloads.append({
                    "order_id": order["id"],
                    "order_number": order["order_number"],
                    "product_id": product["id"],
                    "product_title": product["title"],
                    "license_name": item["license_name"],
                    "files": product["files"],
                    "purchased_at": order["created_at"]
                })
    
    return downloads

@api_router.get("/products/{product_id}/ownership")
async def check_product_ownership(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Kullanıcının ürünü satın alıp almadığını kontrol et
    Check if user has purchased the product
    """
    order = await db.orders.find_one({
        "user_id": current_user["sub"],
        "status": "paid",
        "items.product_id": product_id
    })
    
    return {
        "has_purchased": bool(order),
        "product_id": product_id
    }

@api_router.get("/download/{product_id}/{file_index}/token")
async def generate_download_token(
    product_id: str,
    file_index: int,
    current_user: dict = Depends(get_current_user)
):
    """
    \u0130ndirme token\u0131 olu\u015ftur - Generate download token
    G\u00fcvenli indirme i\u00e7in - For secure download
    """
    # Kullan\u0131c\u0131n\u0131n bu \u00fcr\u00fcn\u00fc sat\u0131n ald\u0131\u011f\u0131n\u0131 kontrol et - Verify user purchased this product
    order = await db.orders.find_one({
        "user_id": current_user["sub"],
        "status": "paid",
        "items.product_id": product_id
    })
    
    if not order:
        raise HTTPException(status_code=403, detail="Product not purchased")
    
    # Kullan\u0131c\u0131 ban kontrol\u00fc - Check if user is banned
    user = await db.users.find_one({"id": current_user["sub"]})
    if user and user.get("is_banned", False):
        raise HTTPException(status_code=403, detail="Account banned")
    
    # \u00dcr\u00fcn\u00fc bul - Find product
    product = await db.products.find_one({"id": product_id})
    if not product or file_index >= len(product["files"]):
        raise HTTPException(status_code=404, detail="File not found")
    
    file_info = product["files"][file_index]
    
    # Token olu\u015ftur - Create token
    token_manager = DownloadTokenManager(db)
    token = await token_manager.create_token(
        current_user["sub"],
        product_id,
        file_info["file_path"],
        expires_minutes=30
    )
    
    return {"download_token": token}

@api_router.get("/download/file/{token}")
async def download_file(
    token: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Dosya indir - Download file
    Token tabanl\u0131 g\u00fcvenli indirme - Token-based secure download
    """
    token_manager = DownloadTokenManager(db)
    file_path = await token_manager.validate_and_use_token(token, current_user["sub"])
    
    if not file_path:
        raise HTTPException(status_code=403, detail="Invalid or expired token")
    
    # Dosya var m\u0131 kontrol - Check if file exists
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    # \u0130ndirme kayd\u0131 olu\u015ftur - Create download log
    await db.downloads.insert_one({
        "id": str(uuid.uuid4()),
        "user_id": current_user["sub"],
        "token": token,
        "file_path": file_path,
        "downloaded_at": datetime.now(timezone.utc).isoformat()
    })
    
    return FileResponse(file_path)

# ============================================
# FAVORITES & REVIEWS
# ============================================

@api_router.post("/favorites/{product_id}")
async def add_favorite(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Favorilere ekle - Add to favorites
    DB'ye kaydedilir ve favori say\u0131s\u0131 g\u00fcncellenir
    """
    # Zaten favori mi kontrol - Check if already favorite
    existing = await db.favorites.find_one({
        "user_id": current_user["sub"],
        "product_id": product_id
    })
    
    if existing:
        return {"message": "Already in favorites", "favorite_id": existing["id"]}
    
    # Favoriye ekle - Add to favorites
    favorite_id = str(uuid.uuid4())
    await db.favorites.insert_one({
        "id": favorite_id,
        "user_id": current_user["sub"],
        "product_id": product_id,
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    # \u00dcr\u00fcn sayac\u0131n\u0131 art\u0131r - Increment product counter
    await db.products.update_one(
        {"id": product_id},
        {"$inc": {"favorite_count": 1}}
    )
    
    return {
        "message": "\u00dcr\u00fcn favorilerinize eklendi",
        "favorite_id": favorite_id,
        "product_id": product_id
    }

@api_router.delete("/favorites/{product_id}")
async def remove_favorite(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Favorilerden \u00e7\u0131kar - Remove from favorites"""
    result = await db.favorites.delete_one({
        "user_id": current_user["sub"],
        "product_id": product_id
    })
    
    if result.deleted_count > 0:
        # \u00dcr\u00fcn sayac\u0131n\u0131 azalt - Decrement product counter
        await db.products.update_one(
            {"id": product_id},
            {"$inc": {"favorite_count": -1}}
        )
    
    return {"message": "Removed from favorites"}

@api_router.post("/reviews", response_model=ReviewResponse)
async def create_review(
    review_data: ReviewCreate,
    current_user: dict = Depends(get_current_user)
):
    """Yorum yap - Create review"""
    # Kullan\u0131c\u0131 bu \u00fcr\u00fcn\u00fc sat\u0131n ald\u0131 m\u0131 kontrol - Check if user purchased this product
    order = await db.orders.find_one({
        "user_id": current_user["sub"],
        "status": "paid",
        "items.product_id": review_data.product_id
    })
    
    if not order:
        raise HTTPException(status_code=403, detail="You must purchase the product to review")
    
    # Kullan\u0131c\u0131 bilgisi - User info
    user = await db.users.find_one({"id": current_user["sub"]})
    
    review_doc = review_data.model_dump()
    review_doc["id"] = str(uuid.uuid4())
    review_doc["user_id"] = current_user["sub"]
    review_doc["user_name"] = user["full_name"]
    review_doc["created_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.reviews.insert_one(review_doc)
    
    # \u00dcr\u00fcn ortalama puan\u0131n\u0131 g\u00fcncelle - Update product average rating
    reviews = await db.reviews.find({"product_id": review_data.product_id}).to_list(1000)
    avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
    
    await db.products.update_one(
        {"id": review_data.product_id},
        {"$set": {"average_rating": avg_rating, "review_count": len(reviews)}}
    )
    
    return ReviewResponse(**review_doc)

# ============================================
# ADMIN - SYSTEM SETTINGS
# ============================================

@api_router.get("/admin/settings")
async def get_admin_settings(current_admin: dict = Depends(get_current_admin)):
    """Sistem ayarlar\u0131n\u0131 getir - Get system settings"""
    settings = await db.admin_settings.find_one({"type": "general"}, {"_id": 0})
    if not settings:
        # Varsay\u0131lan ayarlar - Default settings
        settings = {
            "type": "general",
            "site_name": "Digital Marketplace",
            "tax_rate": 0.0,
            "smtp_host": "",
            "smtp_port": 587,
            "smtp_user": "",
            "smtp_password": "",
            "force_2fa": False,
            "enable_2fa_admin": False,  # 2FA admin için varsayılan kapalı
            "enable_2fa_users": False   # 2FA kullanıcılar için varsayılan kapalı
        }
    return settings

@api_router.put("/admin/settings")
async def update_admin_settings(
    settings_data: dict,
    current_admin: dict = Depends(get_current_admin)
):
    """Sistem ayarlar\u0131n\u0131 g\u00fcncelle - Update system settings"""
    await db.admin_settings.update_one(
        {"type": "general"},
        {"$set": settings_data},
        upsert=True
    )
    return {"message": "Settings updated successfully"}

@api_router.get("/admin/products/all", response_model=ProductListResponse)
async def get_all_products_admin(
    current_admin: dict = Depends(get_current_admin),
    page: int = 1,
    page_size: int = 20
):
    """
    Tüm ürünleri getir (admin) - Get all products (admin)
    Aktif olmayan ürünleri de içerir - Includes inactive products
    """
    query = {}
    total = await db.products.count_documents(query)
    
    products = await db.products.find(query, {"_id": 0}) \
        .skip((page - 1) * page_size) \
        .limit(page_size) \
        .to_list(page_size)
    
    return ProductListResponse(
        products=[ProductResponse(**p) for p in products],
        total=total,
        page=page,
        page_size=page_size
    )

@api_router.post("/admin/reviews/manual", response_model=ReviewResponse)
async def create_manual_review(
    review_data: dict,
    current_admin: dict = Depends(get_current_admin)
):
    """
    Manuel yorum oluştur (admin) - Create manual review (admin)
    Admin demo/test yorumları ekleyebilir - Admin can add demo/test reviews
    """
    review_doc = {
        "id": str(uuid.uuid4()),
        "product_id": review_data["product_id"],
        "user_id": "admin",
        "user_name": review_data.get("user_name", "Verified Buyer"),
        "rating": review_data["rating"],
        "comment": review_data.get("comment", ""),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.reviews.insert_one(review_doc)
    
    # Ürün ortalama puanını güncelle - Update product average rating
    reviews = await db.reviews.find({"product_id": review_data["product_id"]}).to_list(1000)
    avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
    
    await db.products.update_one(
        {"id": review_data["product_id"]},
        {"$set": {"average_rating": avg_rating, "review_count": len(reviews)}}
    )
    
    return ReviewResponse(**review_doc)

@api_router.delete("/admin/reviews/{review_id}")
async def delete_review(
    review_id: str,
    current_admin: dict = Depends(get_current_admin)
):
    """Yorum sil (admin) - Delete review (admin)"""
    review = await db.reviews.find_one({"id": review_id})
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    await db.reviews.delete_one({"id": review_id})
    
    # Ürün ortalama puanını güncelle - Update product average rating
    reviews = await db.reviews.find({"product_id": review["product_id"]}).to_list(1000)
    if reviews:
        avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
        await db.products.update_one(
            {"id": review["product_id"]},
            {"$set": {"average_rating": avg_rating, "review_count": len(reviews)}}
        )
    else:
        await db.products.update_one(
            {"id": review["product_id"]},
            {"$set": {"average_rating": 0.0, "review_count": 0}}
        )
    
    return {"message": "Review deleted successfully"}

# ============================================
# STRIPE WEBHOOK
# ============================================

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """
    Stripe webhook - Stripe webhook handler
    \u00d6deme onaylar\u0131n\u0131 i\u015fler - Handles payment confirmations
    """
    try:
        payload = await request.body()
        signature = request.headers.get("Stripe-Signature", "")
        
        # Provider al - Get provider
        provider = await PaymentProviderFactory.get_enabled_provider(db, "stripe")
        
        # Webhook i\u015fle - Handle webhook
        webhook_result = await provider.handle_webhook(payload, signature)
        
        # \u00d6deme durumunu g\u00fcncelle - Update payment status
        if webhook_result["event_type"] in ["payment.success", "checkout.session.completed"]:
            payment = await db.payments.find_one({"session_id": webhook_result["payment_id"]})
            
            if payment and payment["status"] != "completed":
                # Payment'i g\u00fcncelle - Update payment
                await db.payments.update_one(
                    {"session_id": webhook_result["payment_id"]},
                    {"$set": {"status": "completed"}}
                )
                
                # Sipari\u015fi g\u00fcncelle - Update order
                await db.orders.update_one(
                    {"id": payment["order_id"]},
                    {"$set": {"status": "paid"}}
                )
        
        return {"status": "success"}
    
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

# ============================================
# HEALTH CHECK
# ============================================

@api_router.get("/health")
async def health_check():
    """Sa\u011fl\u0131k kontrol\u00fc - Health check"""
    return {
        "status": "healthy",
        "service": "digital-marketplace-api",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# Router'i uygulamaya ekle - Include router in app
app.include_router(api_router)

@app.on_event("shutdown")
async def shutdown_db_client():
    """MongoDB ba\u011flant\u0131s\u0131n\u0131 kapat - Close MongoDB connection"""
    client.close()
