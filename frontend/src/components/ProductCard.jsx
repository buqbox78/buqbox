// Product Card Component
// Displays product in grid with image, title, price

import React from 'react';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardFooter } from './ui/card';
import { Badge } from './ui/badge';
import { Heart, Star } from 'lucide-react';
import { Button } from './ui/button';

export default function ProductCard({ product }) {
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const featuredImage = product.images?.find(img => img.is_featured) || product.images?.[0];
  const minPrice = Math.min(...(product.licenses?.map(l => l.price) || [0]));
  
  // İndirim hesapla - Calculate discount
  const getDiscountedPrice = () => {
    if (!product.discount?.enabled) return minPrice;
    
    const now = new Date();
    if (product.discount.start_date && new Date(product.discount.start_date) > now) return minPrice;
    if (product.discount.end_date && new Date(product.discount.end_date) < now) return minPrice;
    
    if (product.discount.type === 'percentage') {
      return minPrice * (1 - product.discount.value / 100);
    } else {
      return Math.max(0, minPrice - product.discount.value);
    }
  };
  
  const hasDiscount = product.discount?.enabled;
  const discountedPrice = hasDiscount ? getDiscountedPrice() : minPrice;

  const handleFavorite = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    
    if (!isAuthenticated) {
      toast.error('Favorilere eklemek için giriş yapın');
      navigate('/login');
      return;
    }

    try {
      const response = await favoritesAPI.add(product.id);
      toast.success(response.data.message || 'Ürün favorilerinize eklendi');
    } catch (error) {
      if (error.response?.data?.message) {
        toast.info(error.response.data.message);
      } else {
        toast.error('Favorilere eklenemedi');
      }
    }
  };

  return (
    <Card 
      className="group relative overflow-hidden hover:shadow-hover transition-all duration-300"
      data-testid={`product-card-${product.id}`}
    >
      <Link to={`/products/${product.id}`}>
        <div className="relative aspect-[4/3] overflow-hidden bg-muted">
          {featuredImage ? (
            <img
              src={featuredImage.url}
              alt={product.title}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
              loading="lazy"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center text-muted-foreground">
              No image
            </div>
          )}
          
          {/* Favorite Button */}
          <Button
            variant="ghost"
            size="icon"
            className="absolute top-2 right-2 bg-background/80 backdrop-blur-sm hover:bg-background"
            onClick={(e) => {
              e.preventDefault();
              // Handle favorite toggle
            }}
            data-testid={`favorite-button-${product.id}`}
          >
            <Heart className="h-4 w-4" />
          </Button>
          
          {/* Discount Badge */}
          {hasDiscount && (
            <Badge className="absolute top-2 left-2 bg-red-500 text-white font-bold">
              {product.discount.type === 'percentage' 
                ? `-${product.discount.value}%` 
                : `-$${product.discount.value}`}
            </Badge>
          )}
        </div>

        <CardContent className="p-4">
          {/* Category Badge */}
          {product.category_name && (
            <Badge variant="secondary" className="mb-2 text-xs">
              {product.category_name}
            </Badge>
          )}

          {/* Title */}
          <h3 className="font-heading font-medium text-lg mb-2 line-clamp-2 group-hover:text-primary transition-colors">
            {product.title}
          </h3>

          {/* Rating */}
          {product.average_rating > 0 && (
            <div className="flex items-center gap-1 mb-2">
              <Star className="h-4 w-4 fill-accent text-accent" />
              <span className="text-sm font-medium">{product.average_rating.toFixed(1)}</span>
              <span className="text-xs text-muted-foreground">({product.review_count})</span>
            </div>
          )}
        </CardContent>

        <CardFooter className="p-4 pt-0 flex items-center justify-between">
          <div>
            <p className="text-xs text-muted-foreground">Starting at</p>
            <div className="flex items-baseline gap-2">
              {hasDiscount && (
                <p className="text-sm text-muted-foreground line-through">${minPrice.toFixed(2)}</p>
              )}
              <p className="text-2xl font-bold">${discountedPrice.toFixed(2)}</p>
            </div>
          </div>
          
          {/* Favorite Count */}
          {product.favorite_count > 0 && (
            <div className="flex items-center gap-1 text-muted-foreground">
              <Heart className="h-3 w-3 fill-current" />
              <span className="text-xs">{product.favorite_count}</span>
            </div>
          )}
        </CardFooter>
      </Link>
    </Card>
  );
}
