// Admin Dashboard Page
// Admin panel for managing products, reviews, settings
/*
 ADMİN PANELİ - ADMIN PANEL
 - Ürün yönetimi (indirim, lisans, fiyat)
 - Yorum yönetimi (manuel ekleme, silme)
 - 2FA ayarları (admin/kullanıcı için aç/kapa)
 - Sistem ayarları
 */

import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { adminAPI, productsAPI } from '../services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Switch } from '../components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { 
  Settings, 
  ShoppingBag, 
  Star, 
  Shield, 
  Users,
  BarChart3
} from 'lucide-react';
import { toast } from 'sonner';

export default function AdminDashboard() {
  const { user, isAdmin, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated || !isAdmin) {
      navigate('/login');
      return;
    }
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [productsRes, settingsRes] = await Promise.all([
        adminAPI.getAllProducts({ page: 1, page_size: 10 }),
        adminAPI.getSettings()
      ]);
      setProducts(productsRes.data.products);
      setSettings(settingsRes.data);
    } catch (error) {
      console.error('Failed to load admin data:', error);
      toast.error('Failed to load admin data');
    } finally {
      setLoading(false);
    }
  };

  const handleSettingsUpdate = async (key, value) => {
    try {
      const updatedSettings = { ...settings, [key]: value };
      await adminAPI.updateSettings(updatedSettings);
      setSettings(updatedSettings);
      toast.success('Settings updated successfully');
    } catch (error) {
      console.error('Failed to update settings:', error);
      toast.error('Failed to update settings');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="min-h-screen py-12 px-6 md:px-12 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-heading font-semibold mb-2">Admin Dashboard</h1>
        <p className="text-muted-foreground">Manage your digital marketplace</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Products</CardTitle>
            <ShoppingBag className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{products.length}</div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Rating</CardTitle>
            <Star className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {(products.reduce((acc, p) => acc + p.average_rating, 0) / products.length).toFixed(1)}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Discounts</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {products.filter(p => p.discount?.enabled).length}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Users</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">2</div>
          </CardContent>
        </Card>
      </div>

      {/* Main Content */}
      <Tabs defaultValue="products" className="space-y-6">
        <TabsList>
          <TabsTrigger value="products">Products</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
        </TabsList>

        {/* Products Tab */}
        <TabsContent value="products" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Product Management</CardTitle>
              <CardDescription>
                View and manage all products, discounts, and pricing
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {products.slice(0, 5).map((product) => (
                  <div key={product.id} className="border rounded-lg p-4 flex items-center justify-between">
                    <div className="flex-1">
                      <h4 className="font-medium">{product.title}</h4>
                      <div className="flex items-center gap-4 mt-2 text-sm text-muted-foreground">
                        <span>⭐ {product.average_rating.toFixed(1)}</span>
                        <span>❤️ {product.favorite_count}</span>
                        {product.discount?.enabled && (
                          <span className="text-red-500 font-medium">
                            {product.discount.type === 'percentage' 
                              ? `-${product.discount.value}%` 
                              : `-$${product.discount.value}`}
                          </span>
                        )}
                      </div>
                    </div>
                    <Button variant="outline" size="sm">
                      Edit
                    </Button>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Settings Tab */}
        <TabsContent value="settings" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>General Settings</CardTitle>
              <CardDescription>
                Configure marketplace settings and preferences
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label>Site Name</Label>
                <Input 
                  value={settings?.site_name || ''} 
                  onChange={(e) => handleSettingsUpdate('site_name', e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label>Tax Rate (%)</Label>
                <Input 
                  type="number" 
                  value={settings?.tax_rate || 0} 
                  onChange={(e) => handleSettingsUpdate('tax_rate', parseFloat(e.target.value))}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Security Tab */}
        <TabsContent value="security" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>
                <div className="flex items-center gap-2">
                  <Shield className="h-5 w-5" />
                  Authentication Settings
                </div>
              </CardTitle>
              <CardDescription>
                Control 2FA settings for admin and users
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label className="text-base">Enable 2FA for Admin</Label>
                  <p className="text-sm text-muted-foreground">
                    Require two-factor authentication for admin accounts
                  </p>
                </div>
                <Switch
                  checked={settings?.enable_2fa_admin || false}
                  onCheckedChange={(checked) => handleSettingsUpdate('enable_2fa_admin', checked)}
                  data-testid="admin-2fa-toggle"
                />
              </div>

              <div className="flex items-center justify-between">
                <div className="space-y-0.5">
                  <Label className="text-base">Enable 2FA for Users</Label>
                  <p className="text-sm text-muted-foreground">
                    Allow users to enable two-factor authentication
                  </p>
                </div>
                <Switch
                  checked={settings?.enable_2fa_users || false}
                  onCheckedChange={(checked) => handleSettingsUpdate('enable_2fa_users', checked)}
                  data-testid="user-2fa-toggle"
                />
              </div>

              <div className="bg-muted p-4 rounded-lg">
                <p className="text-sm">
                  <strong>Note:</strong> 2FA is currently disabled by default. 
                  Enable these options to require email-based two-factor authentication.
                </p>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
