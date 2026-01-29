# Ödeme sağlayıcı temel sınıfı - Payment provider base class
# Tüm ödeme sağlayıcıları bu interface'i implement eder
# All payment providers implement this interface

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class PaymentProviderBase(ABC):
    """
    Ödeme sağlayıcı temel sınıfı - Payment provider base class
    Tüm ödeme entegrasyonları bu sınıftan türetilir
    All payment integrations derive from this class
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Args:
            config: Ödeme sağlayıcı yapılandırması (API keys, etc.)
                   Payment provider configuration
        """
        self.config = config
        self.is_test_mode = config.get("is_test_mode", True)
    
    @abstractmethod
    async def create_payment(self, amount: float, currency: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ödeme oluştur - Create payment
        
        Args:
            amount: Tutar - Amount
            currency: Para birimi (usd, eur, etc.) - Currency
            metadata: Sipariş bilgileri - Order information
        
        Returns:
            {
                "payment_url": str,  # Kullanıcının yönlendirileceği URL - URL to redirect user
                "payment_id": str,   # Ödeme ID - Payment ID
                "session_id": str    # Oturum ID - Session ID
            }
        """
        pass
    
    @abstractmethod
    async def verify_payment(self, payment_id: str) -> Dict[str, Any]:
        """
        Ödeme durumunu kontrol et - Verify payment status
        
        Args:
            payment_id: Ödeme ID - Payment ID
        
        Returns:
            {
                "status": str,           # "pending", "completed", "failed"
                "amount": float,
                "currency": str,
                "metadata": dict
            }
        """
        pass
    
    @abstractmethod
    async def create_subscription(self, plan_id: str, customer_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Abonelik oluştur - Create subscription
        
        Args:
            plan_id: Plan ID
            customer_id: Müşteri ID - Customer ID
            metadata: Ek bilgiler - Additional information
        
        Returns:
            {
                "subscription_id": str,
                "status": str,
                "next_billing_date": str
            }
        """
        pass
    
    @abstractmethod
    async def cancel_subscription(self, subscription_id: str) -> bool:
        """
        Aboneliği iptal et - Cancel subscription
        
        Args:
            subscription_id: Abonelik ID - Subscription ID
        
        Returns:
            Başarılıysa True - True if successful
        """
        pass
    
    @abstractmethod
    async def handle_webhook(self, payload: Dict[str, Any], signature: str) -> Dict[str, Any]:
        """
        Webhook işle - Handle webhook
        
        Args:
            payload: Webhook verisi - Webhook data
            signature: İmza - Signature
        
        Returns:
            {
                "event_type": str,       # "payment.success", "subscription.cancelled", etc.
                "payment_id": str,
                "status": str,
                "metadata": dict
            }
        """
        pass
