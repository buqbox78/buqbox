# \u00d6rnek veri olu\u015fturma scripti - Sample data generation script
# Demo admin, kategoriler ve \u00f6rnek \u00fcr\u00fcnler olu\u015fturur
# Creates demo admin, categories and sample products

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import uuid
import os
from dotenv import load_dotenv
from pathlib import Path
from utils.auth import hash_password

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB ba\u011flant\u0131s\u0131 - MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Design guidelines'dan g\u00f6rseller - Images from design guidelines
SAMPLE_IMAGES = [
    "https://images.unsplash.com/photo-1743435188586-73f751a36f31?crop=entropy&cs=srgb&fm=jpg&q=85",
    "https://images.unsplash.com/photo-1763259373848-9d56552e2146?crop=entropy&cs=srgb&fm=jpg&q=85",
    "https://images.unsplash.com/photo-1751644332113-2004a1b143f1?crop=entropy&cs=srgb&fm=jpg&q=85",
    "https://images.unsplash.com/photo-1767482712476-7b72663a0120?crop=entropy&cs=srgb&fm=jpg&q=85",
    "https://images.pexels.com/photos/29851960/pexels-photo-29851960.jpeg"
]

async def seed_database():
    """Veritaban\u0131n\u0131 \u00f6rnek verilerle doldur - Seed database with sample data"""
    
    print("\u2705 Clearing existing data...")
    # Sadece test verisini temizle - Only clear test data
    await db.users.delete_many({"email": {"$in": ["demo@marketplace.com", "admin@marketplace.com"]}})
    await db.categories.delete_many({})
    await db.products.delete_many({})
    await db.licenses.delete_many({})
    await db.payment_providers.delete_many({})
    
    # 1. DEMO ADMIN OLU\u015eTUR - CREATE DEMO ADMIN
    print("\u2705 Creating demo admin...")
    admin_id = str(uuid.uuid4())
    admin_doc = {
        "id": admin_id,
        "email": "admin@marketplace.com",
        "password_hash": hash_password("admin123"),  # \u015eifre: admin123 - Password: admin123
        "full_name": "Admin User",
        "role": "admin",
        "is_active": True,
        "is_banned": False,
        "two_factor_enabled": False,  # Varsayılan kapalı - Default disabled (admin panelden açılabilir)
        "abuse_score": 0.0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(admin_doc)
    print(f"   Admin: admin@marketplace.com / admin123")
    
    # 2. DEMO USER OLU\u015eTUR - CREATE DEMO USER
    print("\u2705 Creating demo user...")
    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": "demo@marketplace.com",
        "password_hash": hash_password("demo123"),  # \u015eifre: demo123 - Password: demo123
        "full_name": "Demo User",
        "role": "user",
        "is_active": True,
        "is_banned": False,
        "two_factor_enabled": False,
        "abuse_score": 0.0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    print(f"   User: demo@marketplace.com / demo123")
    
    # 3. L\u0130SANSLARI OLU\u015eTUR - CREATE LICENSES
    print("\u2705 Creating licenses...")
    licenses = [
        {
            "id": str(uuid.uuid4()),
            "name": "Personal License",
            "type": "personal",
            "description": "For personal, non-commercial use only",
            "features": [
                "Use in personal projects",
                "No attribution required",
                "Lifetime updates"
            ],
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Commercial License",
            "type": "commercial",
            "description": "For commercial projects and client work",
            "features": [
                "Use in commercial projects",
                "Client work allowed",
                "No attribution required",
                "Lifetime updates",
                "Priority support"
            ],
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Extended License",
            "type": "extended",
            "description": "For resale and SaaS products",
            "features": [
                "All commercial features",
                "Resale rights",
                "SaaS/product integration",
                "Unlimited projects",
                "Lifetime updates",
                "Premium support"
            ],
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    await db.licenses.insert_many(licenses)
    license_ids = [l["id"] for l in licenses]
    print(f"   Created {len(licenses)} licenses")
    
    # 4. KATEGOR\u0130LER\u0130 OLU\u015eTUR - CREATE CATEGORIES
    print("\u2705 Creating categories...")
    categories = [
        {
            "id": str(uuid.uuid4()),
            "name": "3D Assets",
            "slug": "3d-assets",
            "description": "High-quality 3D models and assets",
            "parent_id": None,
            "is_active": True,
            "show_on_homepage": True,
            "order": 1,
            "product_count": 0,
            "children": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Textures",
            "slug": "textures",
            "description": "Seamless textures and patterns",
            "parent_id": None,
            "is_active": True,
            "show_on_homepage": True,
            "order": 2,
            "product_count": 0,
            "children": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Graphics",
            "slug": "graphics",
            "description": "Vector graphics and illustrations",
            "parent_id": None,
            "is_active": True,
            "show_on_homepage": True,
            "order": 3,
            "product_count": 0,
            "children": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Templates",
            "slug": "templates",
            "description": "Ready-to-use templates",
            "parent_id": None,
            "is_active": True,
            "show_on_homepage": True,
            "order": 4,
            "product_count": 0,
            "children": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Fonts",
            "slug": "fonts",
            "description": "Premium typefaces",
            "parent_id": None,
            "is_active": True,
            "show_on_homepage": True,
            "order": 5,
            "product_count": 0,
            "children": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    await db.categories.insert_many(categories)
    print(f"   Created {len(categories)} categories")
    
    # 5. \u00dcR\u00dcNLER\u0130 OLU\u015eTUR - CREATE PRODUCTS
    print("\u2705 Creating products...")
    products = []
    product_titles = [
        ("Organic Plastic Shapes Pack", "A collection of 50+ abstract 3D shapes perfect for modern designs"),
        ("Swirling Pink Patterns", "Seamless texture pack with 30 unique swirling patterns"),
        ("Geometric Pop Art Kit", "Bold vector graphics inspired by pop art movement"),
        ("Abstract Circular Forms", "Minimalist 3D models for architectural visualization"),
        ("Minimalist Brand Identity", "Complete branding template with logos and mockups"),
        ("Vintage Texture Bundle", "100+ high-resolution vintage textures"),
        ("Modern UI Kit", "Comprehensive UI design system for web and mobile"),
        ("Watercolor Graphics Set", "Hand-painted watercolor elements and backgrounds"),
        ("Retro Badge Collection", "50 vintage badge designs in vector format"),
        ("Architectural Models Pack", "Detailed 3D building models for professionals"),
        ("Nature Texture Library", "Organic textures from wood, stone, and plants"),
        ("Futuristic Interface Kit", "Sci-fi inspired UI components and templates"),
        ("Hand-Drawn Icons", "200+ hand-drawn icons for creative projects"),
        ("Material Shader Pack", "PBR materials and shaders for 3D rendering"),
        ("Typography Poster Templates", "Modern poster designs with bold typography"),
        ("Abstract Background Set", "High-res abstract backgrounds for presentations"),
        ("Character Design Kit", "Character creation assets and templates"),
        ("Motion Graphics Pack", "Animated elements for video projects"),
        ("Industrial Design Models", "Technical 3D models for product design"),
        ("Botanical Illustrations", "Hand-drawn plant and flower illustrations")
    ]
    
    for idx, (title, description) in enumerate(product_titles):
        category_id = categories[idx % len(categories)]["id"]
        
        # Her \u00fcr\u00fcn i\u00e7in 2-3 g\u00f6rsel - 2-3 images per product
        product_images = []
        for img_idx in range(2):
            product_images.append({
                "url": SAMPLE_IMAGES[(idx + img_idx) % len(SAMPLE_IMAGES)],
                "order": img_idx,
                "is_featured": img_idx == 0
            })
        
        # Demo dosyalar - Demo files
        product_files = [
            {
                "filename": f"{title.replace(' ', '_').lower()}_v1.zip",
                "file_path": f"/demo/files/{title.replace(' ', '_').lower()}_v1.zip",
                "file_size": 15728640,  # 15MB
                "file_type": "zip",
                "version": "1.0",
                "is_active": True
            }
        ]
        
        # Lisans fiyatland\u0131rmas\u0131 - License pricing
        product_licenses = [
            {"license_id": license_ids[0], "price": 19.00, "is_available": True},
            {"license_id": license_ids[1], "price": 49.00, "is_available": True},
            {"license_id": license_ids[2], "price": 99.00, "is_available": True}
        ]
        
        # Baz\u0131 \u00fcr\u00fcnlere indirim ekle - Add discount to some products
        discount = None
        if idx % 3 == 0:  # Her 3 \u00fcr\u00fcnden birine indirim - Discount every 3rd product
            discount = {
                "enabled": True,
                "type": "percentage",
                "value": 40.0,
                "start_date": datetime.now(timezone.utc).isoformat(),
                "end_date": (datetime.now(timezone.utc).replace(year=2026)).isoformat()
            }
        elif idx % 5 == 0:  # Her 5. \u00fcr\u00fcne sabit indirim - Fixed discount every 5th product
            discount = {
                "enabled": True,
                "type": "fixed",
                "value": 5.0,
                "start_date": datetime.now(timezone.utc).isoformat(),
                "end_date": (datetime.now(timezone.utc).replace(year=2026)).isoformat()
            }
        
        product = {
            "id": str(uuid.uuid4()),
            "title": title,
            "slug": title.lower().replace(" ", "-"),
            "description": description,
            "sku": f"PROD-{1000 + idx}",
            "category_id": category_id,
            "tags": ["digital", "design", "creative"],
            "is_active": True,
            "publish_at": None,
            "images": product_images,
            "files": product_files,
            "licenses": product_licenses,
            "discount": discount,
            "average_rating": round(3.5 + (idx % 3) * 0.5, 1),  # 3.5 - 5.0 aras\u0131 - Between 3.5-5.0
            "review_count": (idx % 10) + 5,  # 5-14 aras\u0131 yorum - 5-14 reviews
            "favorite_count": (idx % 20) + 10,  # 10-29 aras\u0131 favori - 10-29 favorites
            "download_count": 0,
            "status": "active",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        products.append(product)
    
    await db.products.insert_many(products)
    print(f"   Created {len(products)} products")
    
    # Kategori \u00fcr\u00fcn say\u0131lar\u0131n\u0131 g\u00fcncelle - Update category product counts
    for category in categories:
        count = len([p for p in products if p["category_id"] == category["id"]])
        await db.categories.update_one(
            {"id": category["id"]},
            {"$set": {"product_count": count}}
        )
    
    # 6. \u00d6DEME SA\u011eLAYICILARINI YAP\u0131LANDIR - CONFIGURE PAYMENT PROVIDERS
    print("\u2705 Configuring payment providers...")
    payment_providers = [
        {
            "id": str(uuid.uuid4()),
            "provider": "demo",
            "is_enabled": True,
            "is_test_mode": True,
            "api_key": None,
            "secret_key": None,
            "webhook_secret": None,
            "public_key": None,
            "webhook_url": None,
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "id": str(uuid.uuid4()),
            "provider": "stripe",
            "is_enabled": False,  # Kullan\u0131c\u0131 aktif edecek - User will enable
            "is_test_mode": True,
            "api_key": "sk_test_emergent",
            "secret_key": None,
            "webhook_secret": None,
            "public_key": None,
            "webhook_url": f"{os.getenv('REACT_APP_BACKEND_URL', 'http://localhost:8001')}/api/webhook/stripe",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    await db.payment_providers.insert_many(payment_providers)
    print(f"   Configured {len(payment_providers)} payment providers (DEMO mode enabled)")
    
    print("\n\u2705 Database seeded successfully!")
    print("\n" + "="*60)
    print("LOGIN CREDENTIALS:")
    print("="*60)
    print("Admin:")
    print("  Email: admin@marketplace.com")
    print("  Password: admin123")
    print("  Note: 2FA is DISABLED by default (can be enabled from admin panel)")
    print()
    print("Demo User:")
    print("  Email: demo@marketplace.com")
    print("  Password: demo123")
    print("="*60)
    print("\n\u2705 Created:")
    print(f"  - {len(categories)} categories")
    print(f"  - {len(products)} products")
    print(f"  - {len(licenses)} license types")
    print(f"  - Payment providers configured (DEMO mode)")
    print()
    print("\u26a0\ufe0f  IMPORTANT:")
    print("  - Demo payment mode is ACTIVE (no real payments)")
    print("  - Configure Stripe from admin panel for real payments")
    print("  - Email service requires SENDGRID_API_KEY in .env")
    print()

if __name__ == "__main__":
    asyncio.run(seed_database())
