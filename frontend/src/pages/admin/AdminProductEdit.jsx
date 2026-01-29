/*
 ÜRÜN EKLEME/DÜZENLEME SAYFASI - PRODUCT ADD/EDIT PAGE
 - Yeni ürün ekleme
 - Mevcut ürün düzenleme
 - Tüm alanlar DB'ye kaydedilir
 - Görseller, dosyalar, lisanslar, indirim ayarları
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { adminAPI, categoriesAPI, licensesAPI, productsAPI } from '../../services/api';
import { Button } from '../../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Input } from '../../components/ui/input';
import { Label } from '../../components/ui/label';
import { Textarea } from '../../components/ui/textarea';
import { Switch } from '../../components/ui/switch';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { toast } from 'sonner';
import { Save, ArrowLeft } from 'lucide-react';

export default function AdminProductEdit() {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditMode = Boolean(id);

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [categories, setCategories] = useState([]);
  const [licenses, setLicenses] = useState([]);

  const [formData, setFormData] = useState({
    title: '',
    slug: '',
    description: '',
    category_id: '',
    sku: '',
    tags: [],
    is_active: true,
    images: [
      { url: 'https://images.unsplash.com/photo-1743435188586-73f751a36f31?crop=entropy&cs=srgb&fm=jpg&q=85', order: 0, is_featured: true },
      { url: 'https://images.unsplash.com/photo-1763259373848-9d56552e2146?crop=entropy&cs=srgb&fm=jpg&q=85', order: 1, is_featured: false }
    ],
    files: [
      { filename: 'product_file.zip', file_path: '/demo/product.zip', file_size: 1024000, file_type: 'zip', version: '1.0', is_active: true }
    ],
    licenses: [],
    discount: {
      enabled: false,
      type: 'percentage',
      value: 0,
      start_date: '',
      end_date: ''
    }
  });

  useEffect(() => {
    loadData();
  }, [id]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [categoriesRes, licensesRes] = await Promise.all([
        categoriesAPI.getAll(),
        licensesAPI.getAll()
      ]);

      setCategories(categoriesRes.data);
      setLicenses(licensesRes.data);

      // Eğer düzenleme modundaysa ürünü yükle
      if (isEditMode) {
        const productRes = await productsAPI.getOne(id);
        setFormData({
          ...productRes.data,
          discount: productRes.data.discount || { enabled: false, type: 'percentage', value: 0 }
        });
      } else {
        // Yeni ürün - default lisans fiyatları
        const defaultLicenses = licensesRes.data.map(lic => ({
          license_id: lic.id,
          price: 19.00,
          is_available: true
        }));
        setFormData(prev => ({ ...prev, licenses: defaultLicenses }));
      }
    } catch (error) {
      console.error('Failed to load data:', error);
      toast.error('Veri yüklenemedi');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    // Validasyon
    if (!formData.title || !formData.category_id) {
      toast.error('Başlık ve kategori zorunludur');
      return;
    }

    setSaving(true);
    try {
      if (isEditMode) {
        await productsAPI.update(id, formData);
        toast.success('Ürün güncellendi');
      } else {
        await productsAPI.create(formData);
        toast.success('Ürün oluşturuldu');
      }
      navigate('/admin/products');
    } catch (error) {
      console.error('Save failed:', error);
      toast.error(error.response?.data?.detail || 'Kaydetme başarısız');
    } finally {
      setSaving(false);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleLicensePrice = (licenseId, price) => {
    setFormData(prev => ({
      ...prev,
      licenses: prev.licenses.map(l => 
        l.license_id === licenseId ? { ...l, price: parseFloat(price) } : l
      )
    }));
  };

  const handleDiscountChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      discount: { ...prev.discount, [field]: value }
    }));
  };

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button variant="outline" size="icon" onClick={() => navigate('/admin/products')}>
            <ArrowLeft className="h-4 w-4" />
          </Button>
          <div>
            <h2 className="text-2xl font-semibold">
              {isEditMode ? 'Ürün Düzenle' : 'Yeni Ürün Ekle'}
            </h2>
            <p className="text-sm text-muted-foreground">Tüm değişiklikler DB'ye kaydedilir</p>
          </div>
        </div>
        <Button onClick={handleSave} disabled={saving}>
          <Save className="mr-2 h-4 w-4" />
          {saving ? 'Kaydediliyor...' : 'Kaydet'}
        </Button>
      </div>

      <Tabs defaultValue="general" className="space-y-6">
        <TabsList>
          <TabsTrigger value="general">Genel</TabsTrigger>
          <TabsTrigger value="pricing">Fiyat & Lisans</TabsTrigger>
          <TabsTrigger value="discount">İndirim</TabsTrigger>
        </TabsList>

        {/* Genel Tab */}
        <TabsContent value="general" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Temel Bilgiler</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Başlık *</Label>
                <Input
                  value={formData.title}
                  onChange={(e) => handleInputChange('title', e.target.value)}
                  placeholder="Ürün başlığı"
                />
              </div>

              <div className="space-y-2">
                <Label>Slug</Label>
                <Input
                  value={formData.slug}
                  onChange={(e) => handleInputChange('slug', e.target.value)}
                  placeholder="urun-slug"
                />
              </div>

              <div className="space-y-2">
                <Label>Açıklama</Label>
                <Textarea
                  value={formData.description}
                  onChange={(e) => handleInputChange('description', e.target.value)}
                  placeholder="Ürün açıklaması"
                  rows={4}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label>Kategori *</Label>
                  <Select value={formData.category_id} onValueChange={(v) => handleInputChange('category_id', v)}>
                    <SelectTrigger>
                      <SelectValue placeholder="Kategori seçin" />
                    </SelectTrigger>
                    <SelectContent>
                      {categories.map(cat => (
                        <SelectItem key={cat.id} value={cat.id}>{cat.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>SKU</Label>
                  <Input
                    value={formData.sku}
                    onChange={(e) => handleInputChange('sku', e.target.value)}
                    placeholder="PROD-001"
                  />
                </div>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Aktif</Label>
                  <p className="text-sm text-muted-foreground">Ürünü sitede göster</p>
                </div>
                <Switch
                  checked={formData.is_active}
                  onCheckedChange={(checked) => handleInputChange('is_active', checked)}
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Fiyat & Lisans Tab */}
        <TabsContent value="pricing" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Lisans Fiyatları</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {formData.licenses.map((lic) => {
                const licenseInfo = licenses.find(l => l.id === lic.license_id);
                return (
                  <div key={lic.license_id} className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <p className="font-medium">{licenseInfo?.name || 'License'}</p>
                      <p className="text-sm text-muted-foreground">{licenseInfo?.description}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm">$</span>
                      <Input
                        type="number"
                        step="0.01"
                        value={lic.price}
                        onChange={(e) => handleLicensePrice(lic.license_id, e.target.value)}
                        className="w-24"
                      />
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </TabsContent>

        {/* İndirim Tab */}
        <TabsContent value="discount" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>İndirim Ayarları</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Label>İndirim Aktif</Label>
                  <p className="text-sm text-muted-foreground">İndirim badge'i göster</p>
                </div>
                <Switch
                  checked={formData.discount?.enabled}
                  onCheckedChange={(checked) => handleDiscountChange('enabled', checked)}
                />
              </div>

              {formData.discount?.enabled && (
                <>
                  <div className="space-y-2">
                    <Label>İndirim Tipi</Label>
                    <Select 
                      value={formData.discount.type} 
                      onValueChange={(v) => handleDiscountChange('type', v)}
                    >
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="percentage">Yüzde (%)</SelectItem>
                        <SelectItem value="fixed">Sabit Tutar ($)</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div className="space-y-2">
                    <Label>İndirim Değeri</Label>
                    <Input
                      type="number"
                      value={formData.discount.value}
                      onChange={(e) => handleDiscountChange('value', parseFloat(e.target.value))}
                      placeholder={formData.discount.type === 'percentage' ? '40' : '10'}
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label>Başlangıç Tarihi</Label>
                      <Input
                        type="date"
                        value={formData.discount.start_date?.split('T')[0] || ''}
                        onChange={(e) => handleDiscountChange('start_date', e.target.value)}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label>Bitiş Tarihi</Label>
                      <Input
                        type="date"
                        value={formData.discount.end_date?.split('T')[0] || ''}
                        onChange={(e) => handleDiscountChange('end_date', e.target.value)}
                      />
                    </div>
                  </div>
                </>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
