// Product Detail Page
// Single product view with license selection

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { productsAPI, ordersAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Card, CardContent } from '../components/ui/card';
import { RadioGroup, RadioGroupItem } from '../components/ui/radio-group';
import { Label } from '../components/ui/label';
import { Separator } from '../components/ui/separator';
import { Star, Heart, Download, ShoppingCart, Check } from 'lucide-react';
import { toast } from 'sonner';

export default function ProductDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [product, setProduct] = useState(null);
  const [selectedLicense, setSelectedLicense] = useState(null);
  const [loading, setLoading] = useState(true);
  const [purchasing, setPurchasing] = useState(false);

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
    } catch (error) {
      console.error('Failed to load product:', error);
      toast.error('Product not found');
    } finally {
      setLoading(false);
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
      // Create order
      const orderResponse = await ordersAPI.create({
        items: [
          {
            product_id: product.id,
            license_id: selectedLicense,
          },
        ],
      });

      // Navigate to checkout
      navigate(`/checkout/${orderResponse.data.id}`);
    } catch (error) {
      console.error('Purchase failed:', error);
      toast.error('Failed to create order');
    } finally {
      setPurchasing(false);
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

  const featuredImage = product.images?.find(img => img.is_featured) || product.images?.[0];
  const selectedLicenseData = product.licenses?.find(l => l.license_id === selectedLicense);

  return (
    <div className="min-h-screen py-12 px-6 md:px-12 max-w-7xl mx-auto">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
        {/* Images */}
        <div>
          <div className="sticky top-24">
            <div className="aspect-square rounded-2xl overflow-hidden bg-muted mb-4">
              {featuredImage ? (
                <img
                  src={featuredImage.url}
                  alt={product.title}
                  className="w-full h-full object-cover"
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center text-muted-foreground">
                  No image
                </div>
              )}
            </div>
            
            {/* Thumbnail Gallery */}
            {product.images?.length > 1 && (
              <div className="grid grid-cols-4 gap-2">
                {product.images.map((img, idx) => (
                  <div key={idx} className="aspect-square rounded-lg overflow-hidden bg-muted cursor-pointer hover:opacity-75 transition-opacity">
                    <img src={img.url} alt="" className="w-full h-full object-cover" />
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Product Info */}
        <div>
          <div className="mb-6">
            <Badge variant="secondary" className="mb-2">
              {product.category_name || 'Digital Asset'}
            </Badge>
            <h1 className="text-4xl md:text-5xl font-heading font-semibold tracking-tight mb-4">
              {product.title}
            </h1>
            
            {/* Rating */}
            {product.average_rating > 0 && (
              <div className="flex items-center gap-2 mb-4">
                <div className="flex items-center gap-1">
                  <Star className="h-5 w-5 fill-accent text-accent" />
                  <span className="font-medium">{product.average_rating.toFixed(1)}</span>
                </div>
                <span className="text-muted-foreground">({product.review_count} reviews)</span>
              </div>
            )}

            <p className="text-lg text-muted-foreground leading-relaxed">
              {product.description}
            </p>
          </div>

          <Separator className="my-6" />

          {/* License Selection */}
          <div className="mb-6">
            <h3 className="text-lg font-heading font-medium mb-4">Choose License</h3>
            <RadioGroup value={selectedLicense} onValueChange={setSelectedLicense}>
              <div className="space-y-3">
                {product.licenses?.map((license) => (
                  <Card
                    key={license.license_id}
                    className={`cursor-pointer transition-all ${
                      selectedLicense === license.license_id
                        ? 'border-primary bg-primary/5'
                        : 'hover:border-primary/50'
                    }`}
                    onClick={() => setSelectedLicense(license.license_id)}
                    data-testid={`license-option-${license.license_id}`}
                  >
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between">
                        <div className="flex items-start gap-3">
                          <RadioGroupItem value={license.license_id} id={license.license_id} />
                          <div>
                            <Label htmlFor={license.license_id} className="font-medium cursor-pointer">
                              {license.license_name || 'License'}
                            </Label>
                            <p className="text-sm text-muted-foreground mt-1">
                              For {license.license_name?.toLowerCase()} use
                            </p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="text-2xl font-bold">${license.price.toFixed(2)}</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </RadioGroup>
          </div>

          {/* Actions */}
          <div className="space-y-3">
            <Button
              size="lg"
              className="w-full h-12"
              onClick={handlePurchase}
              disabled={purchasing || !selectedLicense}
              data-testid="purchase-button"
            >
              {purchasing ? (
                <>
                  <div className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full mr-2" />
                  Processing...
                </>
              ) : (
                <>
                  <ShoppingCart className="mr-2 h-5 w-5" />
                  Purchase for ${selectedLicenseData?.price.toFixed(2) || '0.00'}
                </>
              )}
            </Button>
            
            <Button
              variant="outline"
              size="lg"
              className="w-full h-12"
              data-testid="add-to-favorites-button"
            >
              <Heart className="mr-2 h-5 w-5" />
              Add to Favorites
            </Button>
          </div>

          {/* Product Details */}
          <div className="mt-8 space-y-4">
            <h3 className="text-lg font-heading font-medium">What's Included</h3>
            <ul className="space-y-2">
              {product.files?.map((file, idx) => (
                <li key={idx} className="flex items-center gap-2 text-muted-foreground">
                  <Check className="h-4 w-4 text-primary" />
                  <span>{file.filename}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
