# Markopolo AI Chat Interface

A real-time chat interface that connects to various data sources and provides targeted campaign messaging through multiple channels.

## Quick Start

### Using Docker (Recommended)
```bash
# Clone the repository
git clone https://github.com/aqifcse/markopolo-ai-full-stack-challenge.git
cd markopolo-ai-full-stack-challenge

# Start the application
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

### Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm start
```

## Features

### Data Sources
- Facebook Page Integration
- Google Ads Integration
- Shopify Integration

### Communication Channels
- Email (SendGrid)
- SMS (Twilio)
- WhatsApp (Twilio)
- Push Notifications (Firebase)

## Enabling Real Integrations

To use actual data sources and channels instead of mock data, you'll need to configure the credentials in `backend/.env`:

### Facebook Page Integration
1. Create a Facebook Developer account and app at https://developers.facebook.com
2. Follow the detailed setup instructions in [docs/facebook-setup.md](docs/facebook-setup.md)
3. Set up the following in `.env`:
```bash
FACEBOOK_APP_ID=your_app_id
FACEBOOK_APP_SECRET=your_app_secret
FACEBOOK_ACCESS_TOKEN=your_page_access_token  # Must be a valid page access token
```

### Google Ads Integration
1. Set up a Google Ads API access at https://developers.google.com/google-ads/api/docs/start
2. Configure in `.env`:
```bash
GOOGLE_ADS_CLIENT_ID=your_oauth_client_id
GOOGLE_ADS_CLIENT_SECRET=your_oauth_client_secret
GOOGLE_ADS_DEVELOPER_TOKEN=your_developer_token
GOOGLE_ADS_REFRESH_TOKEN=your_refresh_token
```

### Shopify Integration
1. Create a Shopify Partner account and app at https://partners.shopify.com
2. Set in `.env`:
```bash
SHOPIFY_SHOP_URL=your_shop_url.myshopify.com
SHOPIFY_ACCESS_TOKEN=your_access_token
```

### Email Channel (SendGrid)
1. Sign up at https://sendgrid.com and create API key
2. Configure:
```bash
SENDGRID_API_KEY=your_api_key
SENDGRID_FROM_EMAIL=your_verified_sender_email
```

### SMS and WhatsApp Channels (Twilio)
1. Create account at https://www.twilio.com
2. Set up:
```bash
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=your_twilio_phone_number
TWILIO_WHATSAPP_FROM=your_twilio_whatsapp_number
```

### Push Notifications (Firebase)
1. Create a Firebase project at https://console.firebase.google.com
2. Download service account key and configure:
```bash
FIREBASE_CREDENTIALS=path_to_firebase_credentials.json
```

After updating the credentials:
1. Stop the running containers: `docker-compose down`
2. Rebuild and start: `docker-compose up --build`

## Development Notes

- The application runs in demo mode with mock integrations if credentials are not provided
- Each data source and channel can be enabled independently
- API documentation available at http://localhost:8000/docs