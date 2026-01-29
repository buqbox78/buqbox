// Home Page
// Landing page with hero section and featured products

import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { productsAPI, categoriesAPI } from '../services/api';
import ProductCard from '../components/ProductCard';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { ArrowRight, Sparkles } from 'lucide-react';

export default function HomePage() {
  const [featuredProducts, setFeaturedProducts] = useState([]);
  const [topRatedProducts, setTopRatedProducts] = useState([]);
  const [newReleases, setNewReleases] = useState([]);
  const [mostFavorited, setMostFavorited] = useState([]);
  const [categories, setCategories] = useState([]);
  const [categorySections, setCategorySections] = useState({});
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [
        featuredRes,
        topRatedRes,
        newRes,
        favoritedRes,
        categoriesRes
      ] = await Promise.all([
        productsAPI.getFeatured(),
        productsAPI.getTopRated(),
        productsAPI.getNewReleases(),
        productsAPI.getMostFavorited(),
        categoriesAPI.getAll()
      ]);
      
      setFeaturedProducts(featuredRes.data);
      setTopRatedProducts(topRatedRes.data);
      setNewReleases(newRes.data);
      setMostFavorited(favoritedRes.data);
      
      const activeCategories = categoriesRes.data.filter(c => c.show_on_homepage).slice(0, 3);
      setCategories(activeCategories);
      
      // Her kategori için ürün yükle - Load products for each category
      const categoryData = {};
      for (const cat of activeCategories) {
        const res = await productsAPI.getCategoryProducts(cat.id);
        categoryData[cat.id] = res.data;
      }
      setCategorySections(categoryData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen">
      {/* Hero Section - Bento Grid Style */}
      <section className="py-24 md:py-32 px-6 md:px-12 max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-6 h-auto md:h-[80vh]">
          {/* Main Hero Content */}
          <div className="md:col-span-7 flex flex-col justify-center space-y-6" data-testid="hero-section">
            <Badge className="w-fit" variant="secondary">
              <Sparkles className="h-3 w-3 mr-1" />
              Digital Marketplace
            </Badge>
            
            <h1 className="text-5xl md:text-7xl font-heading font-semibold tracking-tight leading-[1.1]">
              Premium Digital
              <br />
              <span className="text-primary">Assets for Creators</span>
            </h1>
            
            <p className="text-lg md:text-xl leading-relaxed text-muted-foreground max-w-xl">
              Discover high-quality 3D models, textures, graphics, and templates. 
              Everything you need to bring your creative vision to life.
            </p>
            
            <div className="flex flex-wrap gap-4">
              <Button 
                size="lg" 
                className="rounded-full h-12 px-8"
                onClick={() => navigate('/products')}
                data-testid="browse-products-button"
              >
                Browse Products
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
              <Button 
                size="lg" 
                variant="outline" 
                className="rounded-full h-12 px-8"
                onClick={() => navigate('/categories')}
                data-testid="explore-categories-button"
              >
                Explore Categories
              </Button>
            </div>
          </div>

          {/* Hero Image */}
          <div className="md:col-span-5 relative">
            <div className="relative h-[400px] md:h-full rounded-2xl overflow-hidden bg-muted">
              <img
                src="https://images.unsplash.com/photo-1758627481741-54ed135e6849?crop=entropy&cs=srgb&fm=jpg&q=85"
                alt="Creative workspace"
                className="w-full h-full object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-background via-transparent to-transparent" />
            </div>
          </div>
        </div>
      </section>

      {/* Categories Section */}
      <section className="py-16 px-6 md:px-12 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-4xl font-heading font-medium tracking-tight">Browse by Category</h2>
            <p className="text-muted-foreground mt-2">Find exactly what you need</p>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
          {categories.map((category) => (
            <Link
              key={category.id}
              to={`/products?category=${category.id}`}
              className="group p-6 rounded-xl border border-border/50 hover:border-primary/20 transition-all bg-muted/30 hover:bg-muted/50"
              data-testid={`category-${category.slug}`}
            >
              <h3 className="font-medium mb-1 group-hover:text-primary transition-colors">
                {category.name}
              </h3>
              <p className="text-sm text-muted-foreground">
                {category.product_count} items
              </p>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-16 px-6 md:px-12 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-4xl font-heading font-medium tracking-tight">🔥 Featured Products</h2>
            <p className="text-muted-foreground mt-2">Handpicked for you</p>
          </div>
          <Button 
            variant="ghost" 
            onClick={() => navigate('/products')}
            data-testid="view-all-products"
          >
            View All
            <ArrowRight className="ml-2 h-4 w-4" />
          </Button>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
            {[...Array(8)].map((_, i) => (
              <div key={i} className="h-80 bg-muted animate-pulse rounded-xl" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-x-8 gap-y-12">
            {featuredProducts.slice(0, 8).map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </section>

      {/* Top Rated */}
      <section className="py-16 px-6 md:px-12 max-w-7xl mx-auto bg-muted/30">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-4xl font-heading font-medium tracking-tight">⭐ Top Rated</h2>
            <p className="text-muted-foreground mt-2">Loved by creators</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-x-8 gap-y-12">
          {topRatedProducts.slice(0, 8).map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>

      {/* New Releases */}
      <section className="py-16 px-6 md:px-12 max-w-7xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-4xl font-heading font-medium tracking-tight">🆕 New Releases</h2>
            <p className="text-muted-foreground mt-2">Fresh off the press</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-x-8 gap-y-12">
          {newReleases.slice(0, 8).map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>

      {/* Most Favorited */}
      <section className="py-16 px-6 md:px-12 max-w-7xl mx-auto bg-muted/30">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-4xl font-heading font-medium tracking-tight">❤️ Most Favorited</h2>
            <p className="text-muted-foreground mt-2">Community favorites</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-x-8 gap-y-12">
          {mostFavorited.slice(0, 8).map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      </section>

      {/* Category Sections */}
      {categories.map((category) => (
        <section key={category.id} className="py-16 px-6 md:px-12 max-w-7xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h2 className="text-4xl font-heading font-medium tracking-tight">{category.name}</h2>
              <p className="text-muted-foreground mt-2">{category.description}</p>
            </div>
            <Button 
              variant="ghost" 
              onClick={() => navigate(`/products?category=${category.id}`)}
            >
              View All
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-x-8 gap-y-12">
            {(categorySections[category.id] || []).map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        </section>
      ))}

      {/* CTA Section */}
      <section className="py-24 px-6 md:px-12 max-w-7xl mx-auto">
        <div className="bg-primary text-primary-foreground rounded-2xl p-12 md:p-16 text-center">
          <h2 className="text-3xl md:text-5xl font-heading font-semibold mb-4">
            Ready to Start Creating?
          </h2>
          <p className="text-lg mb-8 opacity-90 max-w-2xl mx-auto">
            Join thousands of creators and access premium digital assets.
          </p>
          <Button 
            size="lg" 
            variant="secondary"
            className="rounded-full h-12 px-8"
            onClick={() => navigate('/register')}
            data-testid="cta-get-started"
          >
            Get Started Free
          </Button>
        </div>
      </section>
    </div>
  );
}
