from abc import ABC, abstractmethod
from typing import Dict, Any
import sendgrid
from sendgrid.helpers.mail import Mail, Email, Content, To
from twilio.rest import Client
import firebase_admin
from firebase_admin import credentials, messaging
from ..core.config import get_settings

settings = get_settings()

class ChannelService(ABC):
    @abstractmethod
    async def initialize(self) -> bool:
        pass
    
    @abstractmethod
    async def send_message(self, recipient: str, message: str, **kwargs) -> bool:
        pass


class EmailService(ChannelService):
    def __init__(self):
        self.client = None
    
    async def initialize(self) -> bool:
        try:
            self.client = sendgrid.SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
            return True
        except Exception as e:
            print(f"Email service initialization error: {e}")
            return False
    
    async def send_message(self, recipient: str, message: str, **kwargs) -> bool:
        if not self.client:
            raise Exception("Email service not initialized")
        
        subject = kwargs.get('subject', 'New Message from Markopolo')
        
        mail = Mail(
            from_email=Email(settings.SENDGRID_FROM_EMAIL),
            to_emails=To(recipient),
            subject=subject,
            html_content=Content("text/html", message)
        )
        
        try:
            response = self.client.send(mail)
            return response.status_code == 202
        except Exception as e:
            print(f"Email sending error: {e}")
            return False


class SMSService(ChannelService):
    def __init__(self):
        self.client = None
    
    async def initialize(self) -> bool:
        try:
            self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            return True
        except Exception as e:
            print(f"SMS service initialization error: {e}")
            return False
    
    async def send_message(self, recipient: str, message: str, **kwargs) -> bool:
        if not self.client:
            raise Exception("SMS service not initialized")
        
        try:
            message = self.client.messages.create(
                body=message,
                from_=settings.TWILIO_FROM_NUMBER,
                to=recipient
            )
            return bool(message.sid)
        except Exception as e:
            print(f"SMS sending error: {e}")
            return False


class WhatsAppService(ChannelService):
    def __init__(self):
        self.client = None
    
    async def initialize(self) -> bool:
        try:
            self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            return True
        except Exception as e:
            print(f"WhatsApp service initialization error: {e}")
            return False
    
    async def send_message(self, recipient: str, message: str, **kwargs) -> bool:
        if not self.client:
            raise Exception("WhatsApp service not initialized")
        
        try:
            message = self.client.messages.create(
                body=message,
                from_=f"whatsapp:{settings.TWILIO_WHATSAPP_FROM}",
                to=f"whatsapp:{recipient}"
            )
            return bool(message.sid)
        except Exception as e:
            print(f"WhatsApp sending error: {e}")
            return False


class PushNotificationService(ChannelService):
    def __init__(self):
        self.app = None
    
    async def initialize(self) -> bool:
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS)
                self.app = firebase_admin.initialize_app(cred)
            else:
                self.app = firebase_admin.get_app()
            return True
        except Exception as e:
            print(f"Push notification service initialization error: {e}")
            return False
    
    async def send_message(self, recipient: str, message: str, **kwargs) -> bool:
        if not self.app:
            raise Exception("Push notification service not initialized")
        
        try:
            notification = messaging.Notification(
                title=kwargs.get('title', 'New Message'),
                body=message
            )
            
            message = messaging.Message(
                notification=notification,
                token=recipient  # FCM token
            )
            
            response = messaging.send(message)
            return bool(response)
        except Exception as e:
            print(f"Push notification sending error: {e}")
            return False


# Factory for creating channel services
class ChannelFactory:
    @staticmethod
    def get_service(channel_type: str) -> ChannelService:
        if channel_type == "email":
            return EmailService()
        elif channel_type == "sms":
            return SMSService()
        elif channel_type == "whatsapp":
            return WhatsAppService()
        elif channel_type == "push":
            return PushNotificationService()
        else:
            raise ValueError(f"Unknown channel type: {channel_type}")