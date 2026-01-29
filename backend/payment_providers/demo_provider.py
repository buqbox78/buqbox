# Demo ödeme sağlayıcısı - Demo payment provider
# Test amaçlı, gerçek ödeme yapmaz - For testing, no real payment

import uuid
import asyncio
from typing import Dict, Any
from .base import PaymentProviderBase
import logging

logger = logging.getLogger(__name__)

class DemoPaymentProvider(PaymentProviderBase):
    """
    Demo ödeme sağlayıcısı - Demo payment provider
    Test amaçlı, her zaman başarılı döner
    For testing, always returns success
    
    NOT: Sadece test için! Admin panelden devre dışı bırakılmalı
    NOTE: Only for testing! Should be disabled from admin panel
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        logger.warning("DEMO PAYMENT MODE ACTIVE - No real payments will be processed!")
    
    async def create_payment(self, amount: float, currency: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Demo ödeme oluştur - Create demo payment
        Hemen başarılı döner - Returns success immediately
        """
        payment_id = f"demo_{uuid.uuid4().hex[:16]}"
        session_id = f"demo_session_{uuid.uuid4().hex[:16]}"
        
        logger.info(f"[DEMO] Payment created: {payment_id} - Amount: {amount} {currency}")
        
        # Demo ödeme sayfası URL'i - Demo payment page URL
        demo_url = metadata.get("success_url", "").replace("session_id={CHECKOUT_SESSION_ID}", f"session_id={session_id}")
        
        return {
            "payment_url": demo_url,
            "payment_id": payment_id,
            "session_id": session_id,
            "demo_mode": True
        }
    
    async def verify_payment(self, payment_id: str) -> Dict[str, Any]:
        """
        Demo ödeme doğrula - Verify demo payment
        Her zaman başarılı - Always successful
        """
        # Kısa bekleme simülasyonu - Short wait simulation
        await asyncio.sleep(0.5)
        
        logger.info(f"[DEMO] Payment verified: {payment_id}")
        
        return {
            "status": "completed",
            "payment_status": "paid",
            "amount": 0.0,  # Demo'da tutar önemli değil - Amount not important in demo
            "currency": "usd",
            "metadata": {},
            "demo_mode": True
        }
    
    async def create_subscription(self, plan_id: str, customer_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Demo abonelik oluştur - Create demo subscription
        """
        subscription_id = f"demo_sub_{uuid.uuid4().hex[:16]}"
        
        logger.info(f"[DEMO] Subscription created: {subscription_id}")
        
        return {
            "subscription_id": subscription_id,
            "status": "active",
            "next_billing_date": "2025-02-01",
            "demo_mode": True
        }
    
    async def cancel_subscription(self, subscription_id: str) -> bool:
        """
        Demo abonelik iptali - Cancel demo subscription
        """
        logger.info(f"[DEMO] Subscription cancelled: {subscription_id}")
        return True
    
    async def handle_webhook(self, payload: Dict[str, Any], signature: str) -> Dict[str, Any]:
        """
        Demo webhook işleme - Handle demo webhook
        """
        logger.info("[DEMO] Webhook received")
        
        return {
            "event_type": "payment.success",
            "payment_id": "demo_payment",
            "status": "paid",
            "metadata": {},
            "demo_mode": True
        }
