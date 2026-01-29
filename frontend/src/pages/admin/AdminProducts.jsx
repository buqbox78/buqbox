/*
 ADMİN PRODUCTS PAGE - ADMIN PRODUCTS PAGE
 - Tüm ürünleri listele (aktif/pasif)
 - Her ürün için: başlık, durum, fiyat, rating, favori sayısı
 - İndirim varsa badge göster
 - Edit butonu → ürün düzenleme sayfasına yönlendir
 - DB'deki tüm ürün bilgileri buradan yönetilir
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { adminAPI } from '../../services/api';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Badge } from '../../components/ui/badge';
import { Input } from '../../components/ui/input';
import { Star, Heart, Edit, Plus, Search } from 'lucide-react';
import { toast } from 'sonner';

export default function AdminProducts() {
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [totalProducts, setTotalProducts] = useState(0);
  const pageSize = 20;

  useEffect(() => {
    loadProducts();
  }, [currentPage]);

  const loadProducts = async () => {
    try {
      const response = await adminAPI.getAllProducts({
        page: currentPage,
        page_size: pageSize
      });
      setProducts(response.data.products);
      setTotalProducts(response.data.total);
    } catch (error) {
      console.error('Failed to load products:', error);
      toast.error('Failed to load products');
    } finally {
      setLoading(false);
    }
  };

  const filteredProducts = products.filter(p => 
    p.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const totalPages = Math.ceil(totalProducts / pageSize);

  return (
    <div className="space-y-6">
      {/* Header Actions */}
      <div className="flex items-center justify-between">
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        <Button onClick={() => navigate('/admin/products/new')}>
          <Plus className="mr-2 h-4 w-4" />
          Add Product
        </Button>
      </div>

      {/* Products Table */}
      <Card>
        <CardHeader>
          <CardTitle>All Products ({totalProducts})</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full mx-auto" />
            </div>
          ) : (
            <div className="space-y-4">
              {/* Table Header */}
              <div className="grid grid-cols-12 gap-4 pb-3 border-b font-medium text-sm text-muted-foreground">
                <div className="col-span-1">Image</div>
                <div className="col-span-4">Title</div>
                <div className="col-span-1">Status</div>
                <div className="col-span-2">Price</div>
                <div className="col-span-1 text-center">⭐</div>
                <div className="col-span-1 text-center">❤️</div>
                <div className="col-span-2 text-right">Actions</div>
              </div>

              {/* Table Rows */}
              {filteredProducts.map((product) => {
                const minPrice = Math.min(...(product.licenses?.map(l => l.price) || [0]));
                const hasDiscount = product.discount?.enabled;
                const discountedPrice = hasDiscount
                  ? product.discount.type === 'percentage'
                    ? minPrice * (1 - product.discount.value / 100)
                    : Math.max(0, minPrice - product.discount.value)
                  : minPrice;

                return (
                  <div key={product.id} className="grid grid-cols-12 gap-4 py-3 border-b items-center hover:bg-muted/50 transition-colors">
                    {/* Image */}
                    <div className="col-span-1">
                      <div className="w-12 h-12 rounded-lg overflow-hidden bg-muted">
                        {product.images?.[0] ? (
                          <img src={product.images[0].url} alt="" className="w-full h-full object-cover" />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center text-muted-foreground text-xs">
                            No img
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Title */}
                    <div className="col-span-4">
                      <p className="font-medium line-clamp-1">{product.title}</p>
                      <p className="text-xs text-muted-foreground">{product.sku}</p>
                    </div>

                    {/* Status */}
                    <div className="col-span-1">
                      <Badge variant={product.is_active ? "default" : "secondary"}>
                        {product.is_active ? 'Active' : 'Inactive'}
                      </Badge>
                    </div>

                    {/* Price */}
                    <div className="col-span-2">
                      <div className="flex items-center gap-2">
                        {hasDiscount && (
                          <>
                            <span className="text-sm line-through text-muted-foreground">
                              ${minPrice.toFixed(2)}
                            </span>
                            <Badge className="bg-red-500 text-white text-xs">
                              {product.discount.type === 'percentage' 
                                ? `-${product.discount.value}%` 
                                : `-$${product.discount.value}`}
                            </Badge>
                          </>
                        )}
                        <span className="font-bold">${discountedPrice.toFixed(2)}</span>
                      </div>
                    </div>

                    {/* Rating */}
                    <div className="col-span-1 text-center">
                      <div className="flex items-center justify-center gap-1">
                        <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                        <span className="text-sm font-medium">{product.average_rating.toFixed(1)}</span>
                      </div>
                    </div>

                    {/* Favorites */}
                    <div className="col-span-1 text-center">
                      <div className="flex items-center justify-center gap-1">
                        <Heart className="h-4 w-4 fill-red-400 text-red-400" />
                        <span className="text-sm font-medium">{product.favorite_count}</span>
                      </div>
                    </div>

                    {/* Actions */}
                    <div className="col-span-2 text-right">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => navigate(`/admin/products/${product.id}/edit`)}
                      >
                        <Edit className="h-4 w-4 mr-2" />
                        Edit
                      </Button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between mt-6 pt-6 border-t">
              <p className="text-sm text-muted-foreground">
                Page {currentPage} of {totalPages}
              </p>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={currentPage === 1}
                  onClick={() => setCurrentPage(p => p - 1)}
                >
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  disabled={currentPage === totalPages}
                  onClick={() => setCurrentPage(p => p + 1)}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
