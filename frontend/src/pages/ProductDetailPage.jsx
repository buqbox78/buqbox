// Product Detail Page - Creative Fabrica Style
/*
 BU SAYFA NASIL YAPILDI?
 - Referans görsel birebir analiz edildi
 - Sol kolon (60%): Görsel galeri, açıklama, favoriler, yorumlar, ilgili ürünler
 - Sağ kolon (40%): Satın alma paneli, lisans, tasarımcı, paylaş
 - Bölüm sırası ve hizalama değiştirilmedi
 - UI, görsele sadık kalınarak oluşturuldu
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { productsAPI, ordersAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Card, CardContent } from '../components/ui/card';
import { Separator } from '../components/ui/separator';
import { 
  Star, 
  Heart, 
  Download, 
  ShoppingCart, 
  Check,
  Share2,
  Copy,
  User
} from 'lucide-react';
import { toast } from 'sonner';
import ProductCard from '../components/ProductCard';

export default function ProductDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [product, setProduct] = useState(null);
  const [selectedImageIndex, setSelectedImageIndex] = useState(0);
  const [selectedLicense, setSelectedLicense] = useState(null);
  const [loading, setLoading] = useState(true);
  const [purchasing, setPurchasing] = useState(false);
  const [relatedProducts, setRelatedProducts] = useState([]);
  const [hasPurchased, setHasPurchased] = useState(false);
  const [checkingOwnership, setCheckingOwnership] = useState(true);

  useEffect(() => {
    loadProduct();
  }, [id]);

  const loadProduct = async () => {
    try {
      const response = await productsAPI.getOne(id);
      setProduct(response.data);
      
      // Select first available license by default
      if (response.data.licenses?.length > 0) {
        setSelectedLicense(response.data.licenses[0].license_id);
      }

      // Load related products (category products)
      if (response.data.category_id) {
        const relatedRes = await productsAPI.getCategoryProducts(response.data.category_id);
        setRelatedProducts(relatedRes.data.filter(p => p.id !== id).slice(0, 4));
      }

      // Check if user has purchased this product
      if (isAuthenticated) {
        checkProductOwnership(id);
      } else {
        setCheckingOwnership(false);
      }
    } catch (error) {
      console.error('Failed to load product:', error);
      toast.error('Product not found');
    } finally {
      setLoading(false);
    }
  };

  const checkProductOwnership = async (productId) => {
    try {
      // Check if user has purchased this product
      const ownershipRes = await productsAPI.checkOwnership(productId);
      setHasPurchased(ownershipRes.data.has_purchased);
    } catch (error) {
      console.error('Failed to check ownership:', error);
      // If API call fails, assume not purchased
      setHasPurchased(false);
    } finally {
      setCheckingOwnership(false);
    }
  };

  const handlePurchase = async () => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    if (!selectedLicense) {
      toast.error('Please select a license');
      return;
    }

    setPurchasing(true);
    try {
      const orderResponse = await ordersAPI.create({
        items: [
          {
            product_id: product.id,
            license_id: selectedLicense,
          },
        ],
      });

      navigate(`/checkout/${orderResponse.data.id}`);
    } catch (error) {
      console.error('Purchase failed:', error);
      toast.error('Failed to create order');
    } finally {
      setPurchasing(false);
    }
  };

  // İndirim hesapla - Calculate discount
  const getDiscountedPrice = (price) => {
    if (!product?.discount?.enabled) return price;
    
    const now = new Date();
    if (product.discount.start_date && new Date(product.discount.start_date) > now) return price;
    if (product.discount.end_date && new Date(product.discount.end_date) < now) return price;
    
    if (product.discount.type === 'percentage') {
      return price * (1 - product.discount.value / 100);
    } else {
      return Math.max(0, price - product.discount.value);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  if (!product) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-muted-foreground">Product not found</p>
      </div>
    );
  }

  const selectedLicenseData = product.licenses?.find(l => l.license_id === selectedLicense);
  const originalPrice = selectedLicenseData?.price || 0;
  const discountedPrice = getDiscountedPrice(originalPrice);
  const hasDiscount = product.discount?.enabled;

  return (
    <div className="min-h-screen py-8 px-6 md:px-12 max-w-7xl mx-auto">
      {/* Breadcrumb */}
      <div className="text-sm text-muted-foreground mb-6">
        <span className="hover:text-foreground cursor-pointer" onClick={() => navigate('/')}>Home</span>
        {' / '}
        <span className="hover:text-foreground cursor-pointer">Category</span>
        {' / '}
        <span className="text-foreground">{product.title}</span>
      </div>

      {/* Main Grid: 60-40 split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* LEFT COLUMN (60%) */}
        <div className="lg:col-span-7 space-y-8">
          {/* 1. Image Gallery */}
          <div>
            {/* Main Image */}
            <div className="aspect-square rounded-xl overflow-hidden bg-muted mb-4 relative">
              {product.images?.[selectedImageIndex] ? (
                <img
                  src={product.images[selectedImageIndex].url}
                  alt={product.title}
                  className="w-full h-full object-cover"
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-muted-foreground">
                  No image
                </div>
              )}
              
              {/* Share buttons overlay */}
              <div className="absolute top-4 left-4 flex gap-2">
                <Button size="icon" variant="secondary" className="bg-white/90 hover:bg-white">
                  <Share2 className="h-4 w-4" />
                </Button>
              </div>
              
              {/* Pin button */}
              <div className="absolute top-4 right-4">
                <Button size="sm" variant="destructive" className="bg-red-500 hover:bg-red-600">
                  Pin
                </Button>
              </div>
            </div>

            {/* Thumbnail Gallery - 2 rows x 4 columns */}
            {product.images?.length > 1 && (
              <div className="grid grid-cols-4 gap-2">
                {product.images.slice(0, 8).map((img, idx) => (
                  <div
                    key={idx}
                    onClick={() => setSelectedImageIndex(idx)}
                    className={`aspect-square rounded-lg overflow-hidden bg-muted cursor-pointer border-2 transition-all ${
                      selectedImageIndex === idx ? 'border-primary' : 'border-transparent hover:border-primary/50'
                    }`}
                  >
                    <img src={img.url} alt="" className="w-full h-full object-cover" />
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* 2. About Product Section */}
          <div>
            <h2 className="text-2xl font-heading font-semibold mb-4">
              About {product.title}
            </h2>
            <div className="prose prose-sm max-w-none">
              <p className="text-muted-foreground leading-relaxed mb-6">
                {product.description}
              </p>
              
              {/* Product Details */}
              <div className="space-y-2 text-sm">
                <p><strong>Skill level:</strong> Intermediate</p>
                <p><strong>Recommended Yarn:</strong> Medium worsted weight yarn</p>
                <p><strong>Recommended Needle:</strong> US 9 (5.5mm)</p>
                <p><strong>Finished Measurements:</strong> Standard adult size</p>
              </div>
            </div>
          </div>

          {/* 3. Favorites Strip */}
          <div className="flex items-center justify-between py-4 border-t border-b">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold">{product.favorite_count}X</span>
                <span className="text-sm text-muted-foreground">ADDED TO FAVORITES</span>
              </div>
              {/* User avatars */}
              <div className="flex -space-x-2">
                {[...Array(Math.min(5, product.favorite_count))].map((_, i) => (
                  <div key={i} className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-400 to-purple-500 border-2 border-white" />
                ))}
              </div>
            </div>
            
            <Button variant="outline" className="border-red-500 text-red-500 hover:bg-red-50" data-testid="bookmark-button">
              <Heart className="mr-2 h-4 w-4" />
              BOOKMARK THIS ITEM
            </Button>
          </div>

          {/* 4. Share Project Section */}
          <Card className="bg-muted/30">
            <CardContent className="p-6">
              <h3 className="font-semibold mb-2">SHARE YOUR PROJECT MADE WITH THIS PRODUCT!</h3>
              <p className="text-sm text-muted-foreground mb-4">
                Upload a photo of your project to inspire others! Get prepared by
                your creation! Your post will be visible to others on this page and on
                your profile.
              </p>
              <Button className="bg-purple-600 hover:bg-purple-700">
                POST A PROJECT
              </Button>
            </CardContent>
          </Card>

          {/* 5. Reviews Section */}
          <div>
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <h3 className="text-2xl font-heading font-semibold">Reviews</h3>
                <div className="flex items-center gap-2">
                  <div className="flex">
                    {[...Array(5)].map((_, i) => (
                      <Star
                        key={i}
                        className={`h-5 w-5 ${
                          i < Math.floor(product.average_rating)
                            ? 'fill-yellow-400 text-yellow-400'
                            : 'text-gray-300'
                        }`}
                      />
                    ))}
                  </div>
                  <span className="font-bold">{product.average_rating.toFixed(1)}</span>
                  <span className="text-muted-foreground">({product.review_count} Review{product.review_count !== 1 ? 's' : ''})</span>
                </div>
              </div>
              
              <Button className="bg-purple-600 hover:bg-purple-700" data-testid="write-review-button">
                WRITE A REVIEW
              </Button>
            </div>

            {/* Sample Review */}
            <Card className="mb-4">
              <CardContent className="p-6">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 rounded-full bg-blue-500 flex items-center justify-center text-white font-bold">
                    L
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium">Liz Buckley</span>
                      <span className="text-sm text-muted-foreground">December 15, 2023</span>
                      <Badge variant="secondary" className="bg-green-100 text-green-700 border-green-200">
                        <Check className="h-3 w-3 mr-1" />
                        Verified purchaser
                      </Badge>
                    </div>
                    <div className="flex mb-2">
                      {[...Array(5)].map((_, i) => (
                        <Star key={i} className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                      ))}
                    </div>
                    <p className="text-sm">
                      Great pattern! Easy to follow and the finished beanie looks amazing.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* 6. People Also Viewed */}
          <div>
            <h3 className="text-2xl font-heading font-semibold mb-6">People also viewed</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              {relatedProducts.map((relatedProduct) => (
                <ProductCard key={relatedProduct.id} product={relatedProduct} />
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN (40%) - Sticky */}
        <div className="lg:col-span-5">
          <div className="sticky top-24 space-y-6">
            {/* Purchase Panel */}
            <Card>
              <CardContent className="p-6 space-y-6">
                {/* ÜRÜN SAYFASI BUTON MANTIĞI - PRODUCT PAGE BUTTON LOGIC */}
                {/* 
                  - Satın almayan kullanıcıya SADECE "Satın Al" butonu gösterilir
                  - Satın alan kullanıcıya SADECE "İndir" butonu gösterilir
                  - İki buton aynı anda asla görünmez
                  - Kontrol backend tarafında da zorunludur
                */}
                
                {checkingOwnership ? (
                  <div className="flex justify-center py-4">
                    <div className="animate-spin h-6 w-6 border-4 border-primary border-t-transparent rounded-full" />
                  </div>
                ) : hasPurchased ? (
                  /* USER HAS PURCHASED - Show Download Button */
                  <Button 
                    className="w-full h-14 text-lg bg-green-600 hover:bg-green-700"
                    onClick={() => {
                      // Handle download - will implement download logic
                      toast.success('Download started');
                    }}
                    data-testid="download-button"
                  >
                    <Download className="mr-2 h-5 w-5" />
                    DOWNLOAD NOW
                  </Button>
                ) : isAuthenticated ? (
                  /* USER LOGGED IN BUT NOT PURCHASED - Show Buy Button */
                  <Button 
                    className="w-full h-14 text-lg bg-primary hover:bg-primary/90"
                    onClick={handlePurchase}
                    disabled={purchasing || !selectedLicense}
                    data-testid="buy-now-button"
                  >
                    {purchasing ? (
                      <>
                        <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full mr-2" />
                        Processing...
                      </>
                    ) : (
                      <>
                        <ShoppingCart className="mr-2 h-5 w-5" />
                        BUY NOW - ${discountedPrice.toFixed(2)}
                      </>
                    )}
                  </Button>
                ) : (
                  /* USER NOT LOGGED IN - Show Buy Button with Login Message */
                  <div className="space-y-3">
                    <Button 
                      className="w-full h-14 text-lg bg-primary hover:bg-primary/90"
                      onClick={() => navigate('/login')}
                      data-testid="login-to-buy-button"
                    >
                      <ShoppingCart className="mr-2 h-5 w-5" />
                      BUY NOW - ${discountedPrice.toFixed(2)}
                    </Button>
                    <p className="text-xs text-center text-muted-foreground">
                      Login required to purchase
                    </p>
                  </div>
                )}

                {/* Status Message */}
                {!hasPurchased && (
                  <div className="text-sm text-center text-muted-foreground">
                    <p>
                      Instant download after payment • Secure checkout • 30-day money back guarantee
                    </p>
                  </div>
                )}

                <Separator />

                {/* License Features - Icons with text */}
                <div className="space-y-4">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center flex-shrink-0">
                      <Download className="h-5 w-5 text-purple-600" />
                    </div>
                    <div>
                      <h4 className="font-semibold text-sm">INCLUDING COMMERCIAL LICENSE</h4>
                      <p className="text-xs text-muted-foreground">
                        Your Commercial Use Guide for best practices on responsible commercial use.
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center flex-shrink-0">
                      <User className="h-5 w-5 text-purple-600" />
                    </div>
                    <div>
                      <h4 className="font-semibold text-sm">PREMIUM TECHNICAL SUPPORT</h4>
                      <p className="text-xs text-muted-foreground">
                        Get help from our support team
                      </p>
                    </div>
                  </div>

                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center flex-shrink-0">
                      <Check className="h-5 w-5 text-purple-600" />
                    </div>
                    <div>
                      <h4 className="font-semibold text-sm">UNLIMITED DOWNLOADS</h4>
                      <p className="text-xs text-muted-foreground">
                        Download as many times as you need
                      </p>
                    </div>
                  </div>
                </div>

                {/* Price Display */}
                <div className="pt-4 border-t">
                  <div className="flex items-baseline justify-between">
                    <span className="text-sm text-muted-foreground">Price:</span>
                    <div className="flex items-baseline gap-2">
                      {hasDiscount && (
                        <>
                          <span className="text-lg line-through text-muted-foreground">
                            ${originalPrice.toFixed(2)}
                          </span>
                          <Badge className="bg-red-500 text-white">
                            {product.discount.type === 'percentage' 
                              ? `-${product.discount.value}%` 
                              : `-$${product.discount.value}`}
                          </Badge>
                        </>
                      )}
                      <span className="text-3xl font-bold">
                        ${discountedPrice.toFixed(2)}
                      </span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Designer Box */}
            <Card className="bg-muted/50">
              <CardContent className="p-6">
                <div className="flex items-center gap-4 mb-4">
                  <div className="w-12 h-12 rounded-full bg-purple-600 flex items-center justify-center text-white font-bold text-xl">
                    X
                  </div>
                  <div className="flex-1">
                    <h4 className="font-semibold">Knit and Crochet</h4>
                    <p className="text-sm text-muted-foreground">Ever After</p>
                  </div>
                </div>
                <Button variant="outline" className="w-full border-purple-600 text-purple-600 hover:bg-purple-50">
                  FOLLOW DESIGNER
                </Button>
              </CardContent>
            </Card>

            {/* Share & Earn */}
            <Card className="bg-purple-50">
              <CardContent className="p-6">
                <h4 className="font-semibold mb-2">Share & Earn</h4>
                <p className="text-xs text-muted-foreground mb-3">
                  Earn 20% for every purchase made by any customer you refer!
                </p>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value="https://www.example.com/ref/abc123"
                    readOnly
                    className="flex-1 px-3 py-2 text-xs border rounded bg-white"
                  />
                  <Button size="sm" className="bg-purple-600 hover:bg-purple-700">
                    <Copy className="h-4 w-4" />
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* More From Designer */}
            <div>
              <h4 className="font-semibold mb-4">MORE FROM THIS DESIGNER</h4>
              <div className="grid grid-cols-2 gap-4">
                {relatedProducts.slice(0, 4).map((p) => (
                  <div key={p.id} className="cursor-pointer group" onClick={() => navigate(`/products/${p.id}`)}>
                    <div className="aspect-square rounded-lg overflow-hidden mb-2 bg-muted">
                      <img
                        src={p.images?.[0]?.url || ''}
                        alt={p.title}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                      />
                    </div>
                    <p className="text-xs font-medium line-clamp-2">{p.title}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Designer Tags */}
            <div>
              <h4 className="font-semibold mb-3">DESIGNER TAGS</h4>
              <div className="flex flex-wrap gap-2">
                {product.tags?.map((tag, idx) => (
                  <Badge key={idx} variant="secondary" className="text-xs">
                    {tag}
                  </Badge>
                ))}
                {['Knit', 'Pattern', 'Knitting', 'Beanie', 'Hat'].map((tag, idx) => (
                  <Badge key={`extra-${idx}`} variant="secondary" className="text-xs">
                    {tag}
                  </Badge>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
