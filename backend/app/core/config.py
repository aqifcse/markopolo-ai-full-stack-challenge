from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Facebook
    FACEBOOK_APP_ID: str
    FACEBOOK_APP_SECRET: str
    FACEBOOK_ACCESS_TOKEN: str
    
    # Google Ads
    GOOGLE_ADS_CLIENT_ID: str
    GOOGLE_ADS_CLIENT_SECRET: str
    GOOGLE_ADS_DEVELOPER_TOKEN: str
    GOOGLE_ADS_REFRESH_TOKEN: str
    
    # Shopify
    SHOPIFY_SHOP_URL: str
    SHOPIFY_ACCESS_TOKEN: str
    
    # Email (SendGrid)
    SENDGRID_API_KEY: str
    SENDGRID_FROM_EMAIL: str
    
    # SMS (Twilio)
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_FROM_NUMBER: str
    
    # WhatsApp (Twilio)
    TWILIO_WHATSAPP_FROM: str
    
    # Push Notifications (Firebase)
    FIREBASE_CREDENTIALS: str
    
    # MongoDB
    MONGODB_URL: str
    MONGODB_DB_NAME: str = "markopolo"
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()