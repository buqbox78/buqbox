// Dashboard Page
// User dashboard with downloads

import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { downloadsAPI } from '../services/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Download, Calendar } from 'lucide-react';
import { toast } from 'sonner';

export default function DashboardPage() {
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [downloads, setDownloads] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    loadDownloads();
  }, []);

  const loadDownloads = async () => {
    try {
      const response = await downloadsAPI.getAll();
      setDownloads(response.data);
    } catch (error) {
      console.error('Failed to load downloads:', error);
      toast.error('Failed to load downloads');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async (productId, fileIndex) => {
    try {
      const tokenResponse = await downloadsAPI.getToken(productId, fileIndex);
      const downloadUrl = downloadsAPI.download(tokenResponse.data.download_token);
      window.open(downloadUrl, '_blank');
      toast.success('Download started');
    } catch (error) {
      console.error('Download failed:', error);
      toast.error('Download failed');
    }
  };

  return (
    <div className="min-h-screen py-12 px-6 md:px-12 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-4xl font-heading font-semibold mb-2">Dashboard</h1>
        <p className="text-muted-foreground">Welcome back, {user?.full_name}!</p>
      </div>

      {/* Downloads Section */}
      <Card>
        <CardHeader>
          <CardTitle>My Downloads</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8">
              <div className="animate-spin h-8 w-8 border-4 border-primary border-t-transparent rounded-full mx-auto" />
            </div>
          ) : downloads.length > 0 ? (
            <div className="space-y-4">
              {downloads.map((item, idx) => (
                <div key={idx} className="border rounded-lg p-4 hover:bg-muted/50 transition-colors">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="font-medium mb-1">{item.product_title}</h3>
                      <p className="text-sm text-muted-foreground mb-2">
                        License: {item.license_name}
                      </p>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground">
                        <Calendar className="h-3 w-3" />
                        <span>Purchased {new Date(item.purchased_at).toLocaleDateString()}</span>
                      </div>
                    </div>
                    <div>
                      {item.files?.map((file, fileIdx) => (
                        <Button
                          key={fileIdx}
                          size="sm"
                          onClick={() => handleDownload(item.product_id, fileIdx)}
                          data-testid={`download-button-${item.product_id}-${fileIdx}`}
                        >
                          <Download className="h-4 w-4 mr-2" />
                          Download
                        </Button>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <p className="text-muted-foreground mb-4">No purchases yet</p>
              <Button onClick={() => navigate('/products')} data-testid="browse-products-button">
                Browse Products
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
