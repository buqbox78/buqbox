/*
 ADMİN HOMEPAGE BUILDER - ADMIN HOMEPAGE BUILDER
 - Ana sayfa bölümlerini yönet
 - Hero section düzenleme
 - Featured products seçimi
 - Top rated / Most favorited otomatik seçim
 - Kategori bölümleri (her kategoriden 4 ürün)
 - Tüm değişiklikler DB'ye kaydedilir ve anında yansır
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Switch } from '../../components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { adminAPI, categoriesAPI } from '../../services/api';
import { toast } from 'sonner';
import { Save } from 'lucide-react';

export default function AdminHomepage() {
  const [settings, setSettings] = useState({
    hero_title: 'Premium Digital Assets for Creators',
    hero_subtitle: 'Discover high-quality 3D models, textures, graphics, and templates',
    hero_button_text: 'Browse Products',
    hero_button_link: '/products',
    auto_select_featured: true,
    auto_select_top_rated: true,
    auto_select_new_releases: true,
    auto_select_most_favorited: true
  });
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [settingsRes, categoriesRes] = await Promise.all([
        adminAPI.getSettings(),
        categoriesAPI.getAll()
      ]);
      
      // Merge homepage settings
      setSettings(prev => ({
        ...prev,
        ...settingsRes.data
      }));
      
      setCategories(categoriesRes.data);
    } catch (error) {
      console.error('Failed to load data:', error);
      toast.error('Failed to load homepage settings');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await adminAPI.updateSettings(settings);
      toast.success('Homepage settings saved successfully');
    } catch (error) {
      console.error('Failed to save settings:', error);
      toast.error('Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const handleInputChange = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }));
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Homepage Builder</h2>
          <p className="text-sm text-muted-foreground">Manage homepage sections and content</p>
        </div>
        <Button onClick={handleSave} disabled={saving}>
          <Save className="mr-2 h-4 w-4" />
          {saving ? 'Saving...' : 'Save Changes'}
        </Button>
      </div>

      <Tabs defaultValue="hero" className="space-y-6">
        <TabsList>
          <TabsTrigger value="hero">Hero Section</TabsTrigger>
          <TabsTrigger value="sections">Product Sections</TabsTrigger>
          <TabsTrigger value="categories">Categories</TabsTrigger>
        </TabsList>

        {/* Hero Section */}
        <TabsContent value="hero">
          <Card>
            <CardHeader>
              <CardTitle>Hero Section</CardTitle>
              <CardDescription>Main banner at the top of homepage</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label>Hero Title</Label>
                <Input
                  value={settings.hero_title}
                  onChange={(e) => handleInputChange('hero_title', e.target.value)}
                  placeholder="Premium Digital Assets for Creators"
                />
              </div>

              <div className="space-y-2">
                <Label>Hero Subtitle</Label>
                <Input
                  value={settings.hero_subtitle}
                  onChange={(e) => handleInputChange('hero_subtitle', e.target.value)}
                  placeholder="Discover high-quality products..."
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Button Text</Label>
                  <Input
                    value={settings.hero_button_text}
                    onChange={(e) => handleInputChange('hero_button_text', e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label>Button Link</Label>
                  <Input
                    value={settings.hero_button_link}
                    onChange={(e) => handleInputChange('hero_button_link', e.target.value)}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Product Sections */}
        <TabsContent value="sections" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Featured Products</CardTitle>
              <CardDescription>🔥 Top section with handpicked products</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">Auto-select by rating & favorites</p>
                  <p className="text-sm text-muted-foreground">System automatically selects best products</p>
                </div>
                <Switch
                  checked={settings.auto_select_featured}
                  onCheckedChange={(checked) => handleInputChange('auto_select_featured', checked)}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Top Rated Products</CardTitle>
              <CardDescription>⭐ Products with 4.0+ rating</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">Auto-select by rating</p>
                  <p className="text-sm text-muted-foreground">Shows products with highest ratings</p>
                </div>
                <Switch
                  checked={settings.auto_select_top_rated}
                  onCheckedChange={(checked) => handleInputChange('auto_select_top_rated', checked)}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>New Releases</CardTitle>
              <CardDescription>🆕 Recently published products</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">Auto-select by date</p>
                  <p className="text-sm text-muted-foreground">Shows newest products first</p>
                </div>
                <Switch
                  checked={settings.auto_select_new_releases}
                  onCheckedChange={(checked) => handleInputChange('auto_select_new_releases', checked)}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Most Favorited</CardTitle>
              <CardDescription>❤️ Community favorites</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">Auto-select by favorites</p>
                  <p className="text-sm text-muted-foreground">Shows most bookmarked products</p>
                </div>
                <Switch
                  checked={settings.auto_select_most_favorited}
                  onCheckedChange={(checked) => handleInputChange('auto_select_most_favorited', checked)}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Categories */}
        <TabsContent value="categories">
          <Card>
            <CardHeader>
              <CardTitle>Category Sections</CardTitle>
              <CardDescription>Show 4 products from each category on homepage</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {categories.map((category) => (
                  <div key={category.id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <p className="font-medium">{category.name}</p>
                      <p className="text-sm text-muted-foreground">{category.product_count} products</p>
                    </div>
                    <Switch
                      checked={category.show_on_homepage}
                      disabled
                    />
                  </div>
                ))}
              </div>
              <p className="text-xs text-muted-foreground mt-4">
                Note: Category visibility is managed from category settings
              </p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
