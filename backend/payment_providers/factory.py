# Ödeme sağlayıcı fabrikası - Payment provider factory
# Yapılandırmaya göre doğru provider'ı seçer
# Selects the correct provider based on configuration

from typing import Dict, Any
from .base import PaymentProviderBase
from .stripe_provider import StripePaymentProvider
from .demo_provider import DemoPaymentProvider
import logging

logger = logging.getLogger(__name__)

class PaymentProviderFactory:
    """
    Ödeme sağlayıcı fabrikası - Payment provider factory
    
    Admin panelden yapılandırılan ayarlara göre
    doğru ödeme sağlayıcısını seçer ve oluşturur
    
    Selects and creates the correct payment provider
    based on admin panel configuration
    """
    
    @staticmethod
    def create_provider(provider_type: str, config: Dict[str, Any]) -> PaymentProviderBase:
        """
        Provider oluştur - Create provider
        
        Args:
            provider_type: "stripe", "paystack", "generic", "demo"
            config: Provider yapılandırması - Provider configuration
        
        Returns:
            PaymentProviderBase implementasyonu
        """
        provider_type = provider_type.lower()
        
        if provider_type == "stripe":
            logger.info("Creating Stripe payment provider")
            return StripePaymentProvider(config)
        
        elif provider_type == "demo":
            logger.warning("Creating DEMO payment provider - NO REAL PAYMENTS")
            return DemoPaymentProvider(config)
        
        elif provider_type == "paystack":
            # Paystack entegrasyonu daha sonra eklenebilir
            # Paystack integration can be added later
            raise NotImplementedError("Paystack provider not yet implemented")
        
        elif provider_type == "generic":
            # Genel API provider daha sonra eklenebilir
            # Generic API provider can be added later
            raise NotImplementedError("Generic provider not yet implemented")
        
        else:
            raise ValueError(f"Unknown payment provider: {provider_type}")
    
    @staticmethod
    async def get_enabled_provider(db, provider_name: str = None) -> PaymentProviderBase:
        """
        Aktif provider'i veritabanından al - Get active provider from database
        
        Args:
            db: MongoDB database
            provider_name: Belirtilirse o provider, yoksa ilk aktif - Specific provider or first active
        
        Returns:
            PaymentProviderBase implementasyonu
        """
        query = {"is_enabled": True}
        if provider_name:
            query["provider"] = provider_name
        
        provider_config = await db.payment_providers.find_one(query)
        
        if not provider_config:
            # Eğer hiç provider yoksa, demo mode kullan
            # If no provider exists, use demo mode
            logger.warning("No payment provider configured, using DEMO mode")
            return PaymentProviderFactory.create_provider("demo", {"is_test_mode": True})
        
        # Provider oluştur - Create provider
        return PaymentProviderFactory.create_provider(
            provider_config["provider"],
            {
                "api_key": provider_config.get("api_key"),
                "secret_key": provider_config.get("secret_key"),
                "webhook_secret": provider_config.get("webhook_secret"),
                "public_key": provider_config.get("public_key"),
                "is_test_mode": provider_config.get("is_test_mode", True),
                "webhook_url": provider_config.get("webhook_url")
            }
        )
