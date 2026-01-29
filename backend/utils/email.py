# Email gönderme yardımcıları - Email sending utilities
# 2FA, sipariş onayı, bildirimler için

import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class EmailService:
    """
    Email gönderme servisi - Email sending service
    SMTP ayarları .env veya admin panelden yönetilir
    SMTP settings managed from .env or admin panel
    """
    
    def __init__(self):
        self.sendgrid_api_key = os.getenv("SENDGRID_API_KEY")
        self.sender_email = os.getenv("SENDER_EMAIL", "noreply@marketplace.com")
        self.is_enabled = bool(self.sendgrid_api_key)
    
    async def send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """
        Email gönder - Send email
        Returns: Başarılıysa True - True if successful
        """
        if not self.is_enabled:
            logger.warning(f"Email service not configured. Would send to {to_email}: {subject}")
            return False
        
        try:
            message = Mail(
                from_email=self.sender_email,
                to_emails=to_email,
                subject=subject,
                html_content=html_content
            )
            
            sg = SendGridAPIClient(self.sendgrid_api_key)
            response = sg.send(message)
            
            return response.status_code == 202
        except Exception as e:
            logger.error(f"Email send error: {str(e)}")
            return False
    
    async def send_2fa_code(self, to_email: str, code: str) -> bool:
        """2FA kodu gönder - Send 2FA code"""
        subject = "Your 2FA Code - Digital Marketplace"
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #3A5A40;">Two-Factor Authentication</h2>
                <p>Your verification code is:</p>
                <div style="background: #F2F0EB; padding: 20px; text-align: center; font-size: 32px; font-weight: bold; letter-spacing: 5px; margin: 20px 0;">
                    {code}
                </div>
                <p>This code will expire in 10 minutes.</p>
                <p style="color: #78716C; font-size: 12px;">If you didn't request this code, please ignore this email.</p>
            </body>
        </html>
        """
        return await self.send_email(to_email, subject, html_content)
    
    async def send_order_confirmation(self, to_email: str, order_number: str, total: float, items: list) -> bool:
        """Sipariş onay emaili gönder - Send order confirmation email"""
        subject = f"Order Confirmation #{order_number}"
        
        items_html = ""
        for item in items:
            items_html += f"<li>{item.get('product_title')} - {item.get('license_name')} - ${item.get('price')}</li>"
        
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #3A5A40;">Thank You for Your Order!</h2>
                <p>Order Number: <strong>#{order_number}</strong></p>
                <h3>Order Details:</h3>
                <ul>{items_html}</ul>
                <p style="font-size: 18px;">Total: <strong>${total:.2f}</strong></p>
                <p>You can download your files from your dashboard.</p>
                <a href="{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/dashboard/downloads" 
                   style="display: inline-block; background: #3A5A40; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; margin: 20px 0;">
                    View Downloads
                </a>
            </body>
        </html>
        """
        return await self.send_email(to_email, subject, html_content)
    
    async def send_password_reset(self, to_email: str, reset_token: str) -> bool:
        """Şifre sıfırlama emaili gönder - Send password reset email"""
        subject = "Password Reset Request"
        reset_url = f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={reset_token}"
        
        html_content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #3A5A40;">Password Reset Request</h2>
                <p>Click the button below to reset your password:</p>
                <a href="{reset_url}" 
                   style="display: inline-block; background: #3A5A40; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; margin: 20px 0;">
                    Reset Password
                </a>
                <p>This link will expire in 1 hour.</p>
                <p style="color: #78716C; font-size: 12px;">If you didn't request this, please ignore this email.</p>
            </body>
        </html>
        """
        return await self.send_email(to_email, subject, html_content)

# Global email service instance
email_service = EmailService()
