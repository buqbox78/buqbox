# Stripe ödeme sağlayıcısı - Stripe payment provider
# Emergent integrations kütüphanesi kullanılarak

import os
from typing import Dict, Any
from .base import PaymentProviderBase
from emergentintegrations.payments.stripe.checkout import (
    StripeCheckout,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    CheckoutStatusResponse
)
import logging

logger = logging.getLogger(__name__)

class StripePaymentProvider(PaymentProviderBase):
    """
    Stripe ödeme entegrasyonu - Stripe payment integration
    Emergent integrations kütüphanesi kullanır - Uses Emergent integrations library
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        
        # API key al - Get API key
        self.api_key = config.get("api_key") or os.getenv("STRIPE_API_KEY", "sk_test_emergent")
        
        # Test/Live mode kontrol - Test/Live mode check
        if self.is_test_mode and not self.api_key.startswith("sk_test"):
            logger.warning("Test mode enabled but using live API key!")
    
    def _get_stripe_client(self, webhook_url: str) -> StripeCheckout:
        """Stripe client oluştur - Create Stripe client"""
        return StripeCheckout(api_key=self.api_key, webhook_url=webhook_url)
    
    async def create_payment(self, amount: float, currency: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Stripe checkout session oluştur - Create Stripe checkout session
        
        Args:
            amount: Tutar (decimal format: 10.00) - Amount in decimal format
            currency: Para birimi (usd, eur) - Currency
            metadata: order_id, user_id, items gibi bilgiler - Information like order_id, user_id, items
        """
        try:
            # Success ve cancel URL'leri metadata'dan al - Get success and cancel URLs from metadata
            success_url = metadata.get("success_url", "")
            cancel_url = metadata.get("cancel_url", "")
            webhook_url = metadata.get("webhook_url", "")
            
            # Stripe client oluştur - Create Stripe client
            stripe_client = self._get_stripe_client(webhook_url)
            
            # Checkout session request oluştur - Create checkout session request
            checkout_request = CheckoutSessionRequest(
                amount=float(amount),  # Decimal format zorunlu - Decimal format required
                currency=currency,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    "order_id": metadata.get("order_id"),
                    "user_id": metadata.get("user_id"),
                    "source": "digital_marketplace"
                }
            )
            
            # Session oluştur - Create session
            session: CheckoutSessionResponse = await stripe_client.create_checkout_session(checkout_request)
            
            return {
                "payment_url": session.url,
                "payment_id": session.session_id,
                "session_id": session.session_id
            }
        
        except Exception as e:
            logger.error(f"Stripe payment creation error: {str(e)}")
            raise Exception(f"Payment creation failed: {str(e)}")
    
    async def verify_payment(self, payment_id: str) -> Dict[str, Any]:
        """
        Ödeme durumunu kontrol et - Verify payment status
        
        Args:
            payment_id: Stripe session ID
        """
        try:
            # Webhook URL geçici - Temporary webhook URL
            webhook_url = self.config.get("webhook_url", "http://localhost:8001/api/webhook/stripe")
            stripe_client = self._get_stripe_client(webhook_url)
            
            # Durum kontrol - Check status
            status: CheckoutStatusResponse = await stripe_client.get_checkout_status(payment_id)
            
            return {
                "status": "completed" if status.payment_status == "paid" else "pending",
                "payment_status": status.payment_status,
                "amount": status.amount_total / 100.0,  # Cents'den dönüştür - Convert from cents
                "currency": status.currency,
                "metadata": status.metadata
            }
        
        except Exception as e:
            logger.error(f"Stripe payment verification error: {str(e)}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    async def create_subscription(self, plan_id: str, customer_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Stripe abonelik oluştur - Create Stripe subscription
        Şu an temel implementasyon - Basic implementation for now
        """
        # Stripe subscriptions daha sonra eklenebilir - Can add Stripe subscriptions later
        raise NotImplementedError("Stripe subscriptions not yet implemented")
    
    async def cancel_subscription(self, subscription_id: str) -> bool:
        """Aboneliği iptal et - Cancel subscription"""
        raise NotImplementedError("Stripe subscriptions not yet implemented")
    
    async def handle_webhook(self, payload: Dict[str, Any], signature: str) -> Dict[str, Any]:
        """
        Stripe webhook işle - Handle Stripe webhook
        
        Args:
            payload: Webhook body (bytes)
            signature: Stripe-Signature header
        """
        try:
            webhook_url = self.config.get("webhook_url", "")
            stripe_client = self._get_stripe_client(webhook_url)
            
            # Webhook doğrula ve işle - Verify and handle webhook
            webhook_response = await stripe_client.handle_webhook(payload, signature)
            
            return {
                "event_type": webhook_response.event_type,
                "payment_id": webhook_response.session_id,
                "status": webhook_response.payment_status,
                "metadata": webhook_response.metadata
            }
        
        except Exception as e:
            logger.error(f"Stripe webhook error: {str(e)}")
            raise
