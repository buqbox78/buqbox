// Checkout Page
// Payment processing with provider selection

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import { ordersAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { RadioGroup, RadioGroupItem } from '../components/ui/radio-group';
import { Label } from '../components/ui/label';
import { Separator } from '../components/ui/separator';
import { Alert, AlertDescription } from '../components/ui/alert';
import { CheckCircle2, Loader2, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

export default function CheckoutPage() {
  const { orderId } = useParams();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [paymentProvider, setPaymentProvider] = useState('demo');
  const [paymentStatus, setPaymentStatus] = useState(null);

  // Check if returning from payment
  const sessionId = searchParams.get('session_id');

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    if (sessionId) {
      checkPaymentStatus(sessionId);
    } else if (orderId) {
      loadOrder();
    }
  }, [orderId, sessionId]);

  const loadOrder = async () => {
    try {
      // In real app, we'd have an endpoint to get order details
      // For now, we'll simulate it
      setOrder({
        id: orderId,
        total: 49.00,
        items: [],
      });
    } catch (error) {
      console.error('Failed to load order:', error);
      toast.error('Order not found');
    } finally {
      setLoading(false);
    }
  };

  const checkPaymentStatus = async (sessionId) => {
    setProcessing(true);
    let attempts = 0;
    const maxAttempts = 5;

    const pollStatus = async () => {
      try {
        const response = await ordersAPI.checkStatus(sessionId);
        
        if (response.data.status === 'completed' || response.data.payment_status === 'paid') {
          setPaymentStatus('success');
          setProcessing(false);
          toast.success('Payment successful!');
          
          // Redirect to downloads after 2 seconds
          setTimeout(() => {
            navigate('/dashboard/downloads');
          }, 2000);
        } else if (response.data.status === 'expired' || response.data.status === 'failed') {
          setPaymentStatus('failed');
          setProcessing(false);
          toast.error('Payment failed');
        } else if (attempts < maxAttempts) {
          attempts++;
          setTimeout(pollStatus, 2000);
        } else {
          setPaymentStatus('timeout');
          setProcessing(false);
          toast.error('Payment status check timed out');
        }
      } catch (error) {
        console.error('Status check error:', error);
        setPaymentStatus('error');
        setProcessing(false);
      }
    };

    pollStatus();
  };

  const handleCheckout = async () => {
    if (!orderId) return;

    setProcessing(true);
    try {
      const origin = window.location.origin;
      const response = await ordersAPI.checkout({
        order_id: orderId,
        payment_provider: paymentProvider,
        success_url: `${origin}/checkout/${orderId}?session_id={CHECKOUT_SESSION_ID}`,
        cancel_url: `${origin}/checkout/${orderId}`,
      });

      // Redirect to payment URL
      if (response.data.payment_url) {
        window.location.href = response.data.payment_url;
      }
    } catch (error) {
      console.error('Checkout failed:', error);
      toast.error('Failed to initiate payment');
      setProcessing(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  // Payment Success Screen
  if (paymentStatus === 'success') {
    return (
      <div className="min-h-screen flex items-center justify-center px-6">
        <Card className="max-w-md w-full text-center">
          <CardContent className="pt-8 pb-8">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircle2 className="h-8 w-8 text-green-600" />
            </div>
            <h2 className="text-2xl font-heading font-semibold mb-2">Payment Successful!</h2>
            <p className="text-muted-foreground mb-6">
              Your order has been confirmed. You can now download your files.
            </p>
            <Button onClick={() => navigate('/dashboard/downloads')} data-testid="goto-downloads-button">
              Go to Downloads
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  // Processing Screen
  if (processing) {
    return (
      <div className="min-h-screen flex items-center justify-center px-6">
        <Card className="max-w-md w-full text-center">
          <CardContent className="pt-8 pb-8">
            <Loader2 className="h-12 w-12 animate-spin text-primary mx-auto mb-4" />
            <h2 className="text-2xl font-heading font-semibold mb-2">Processing Payment...</h2>
            <p className="text-muted-foreground">
              Please wait while we confirm your payment.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen py-12 px-6 md:px-12 max-w-4xl mx-auto">
      <h1 className="text-3xl font-heading font-semibold mb-8">Checkout</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        {/* Payment Method */}
        <div className="md:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Payment Method</CardTitle>
            </CardHeader>
            <CardContent>
              <Alert className="mb-6" data-testid="demo-mode-alert">
                <AlertCircle className="h-4 w-4" />
                <AlertDescription>
                  <strong>Demo Mode Active:</strong> This is a test payment. No real money will be charged.
                </AlertDescription>
              </Alert>

              <RadioGroup value={paymentProvider} onValueChange={setPaymentProvider}>
                <div className="space-y-3">
                  <div className="flex items-center space-x-3 border rounded-lg p-4 cursor-pointer hover:bg-muted/50" onClick={() => setPaymentProvider('demo')}>
                    <RadioGroupItem value="demo" id="demo" />
                    <Label htmlFor="demo" className="flex-1 cursor-pointer">
                      <div className="font-medium">Demo Payment</div>
                      <div className="text-sm text-muted-foreground">Test payment (no real charge)</div>
                    </Label>
                  </div>

                  <div className="flex items-center space-x-3 border rounded-lg p-4 cursor-pointer hover:bg-muted/50 opacity-50">
                    <RadioGroupItem value="stripe" id="stripe" disabled />
                    <Label htmlFor="stripe" className="flex-1">
                      <div className="font-medium">Credit Card (Stripe)</div>
                      <div className="text-sm text-muted-foreground">Disabled - Admin needs to configure</div>
                    </Label>
                  </div>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>
        </div>

        {/* Order Summary */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle>Order Summary</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Subtotal</span>
                <span>${order?.total?.toFixed(2) || '0.00'}</span>
              </div>
              <Separator />
              <div className="flex justify-between font-semibold text-lg">
                <span>Total</span>
                <span>${order?.total?.toFixed(2) || '0.00'}</span>
              </div>

              <Button 
                className="w-full" 
                size="lg"
                onClick={handleCheckout}
                disabled={processing}
                data-testid="complete-payment-button"
              >
                {processing && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                Complete Payment
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
