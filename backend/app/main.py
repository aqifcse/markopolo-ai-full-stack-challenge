from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Any
import json
import asyncio
from datetime import datetime, timedelta
import pytz

from .data_sources.connectors import DataSourceFactory
from .channels.services import ChannelFactory
from .core.config import get_settings

app = FastAPI()
settings = get_settings()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active connections and service instances
active_connections: List[WebSocket] = []
data_source_instances: Dict[str, Any] = {}
channel_instances: Dict[str, Any] = {}

# Initialize demo data for development
if not any([
    settings.FACEBOOK_ACCESS_TOKEN,
    settings.GOOGLE_ADS_CLIENT_ID,
    settings.SHOPIFY_ACCESS_TOKEN,
    settings.SENDGRID_API_KEY,
    settings.TWILIO_ACCOUNT_SID
]):
    print("Warning: Running in demo mode with mock integrations")

@app.on_event("startup")
async def startup_event():
    # Initialize all channel services
    for channel_type in ["email", "sms", "whatsapp", "push"]:
        service = ChannelFactory.get_service(channel_type)
        await service.initialize()
        channel_instances[channel_type] = service


@app.get("/")
async def root():
    return {"message": "Markopolo AI Chat Backend"}


@app.get("/data-sources")
async def get_data_sources():
    return {
        "facebook_page": {"connected": "facebook_page" in data_source_instances, "name": "Facebook Page"},
        "google_ads": {"connected": "google_ads" in data_source_instances, "name": "Google Ads"},
        "shopify": {"connected": "shopify" in data_source_instances, "name": "Shopify"}
    }


@app.get("/channels")
async def get_channels():
    return {
        "email": {"enabled": channel_instances.get("email") is not None, "name": "Email"},
        "sms": {"enabled": channel_instances.get("sms") is not None, "name": "SMS"},
        "whatsapp": {"enabled": channel_instances.get("whatsapp") is not None, "name": "WhatsApp"},
        "push": {"enabled": channel_instances.get("push") is not None, "name": "Push Notifications"}
    }


@app.post("/data-sources/{source_id}/toggle")
async def toggle_data_source(source_id: str):
    try:
        if source_id not in ["facebook_page", "google_ads", "shopify"]:
            raise HTTPException(status_code=400, detail="Invalid data source")
        
        if source_id in data_source_instances:
            # Disconnect
            await data_source_instances[source_id].disconnect()
            del data_source_instances[source_id]
            return {"connected": False, "name": source_id.replace("_", " ").title()}
        else:
            # Connect
            connector = DataSourceFactory.get_connector(source_id)
            if await connector.connect():
                data_source_instances[source_id] = connector
                return {"connected": True, "name": source_id.replace("_", " ").title()}
            else:
                raise HTTPException(
                    status_code=500, 
                    detail=f"Failed to connect to {source_id}"
                )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/channels/{channel_id}/toggle")
async def toggle_channel(channel_id: str):
    try:
        if channel_id not in ["email", "sms", "whatsapp", "push"]:
            raise HTTPException(status_code=400, detail="Invalid channel")
        
        if channel_instances.get(channel_id):
            # Disable
            channel_instances[channel_id] = None
            return {"enabled": False, "name": channel_id.title()}
        else:
            # Enable
            service = ChannelFactory.get_service(channel_id)
            if await service.initialize():
                channel_instances[channel_id] = service
                return {"enabled": True, "name": channel_id.title()}
            else:
                raise HTTPException(
                    status_code=500, 
                    detail=f"Failed to initialize {channel_id}"
                )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            request = json.loads(data)
            
            # Generate response based on connected data sources
            responses = await generate_campaign_response(request["message"])
            
            # Stream the responses
            for response in responses:
                await websocket.send_text(json.dumps(response))
                await asyncio.sleep(0.5)
                
    except WebSocketDisconnect:
        active_connections.remove(websocket)


async def generate_campaign_response(message: str) -> List[Dict]:
    """Generate campaign response using connected data sources and channels."""
    responses = []
    base_time = datetime.now(pytz.UTC)
    
    try:
        # Collect data from connected sources
        source_data = {}
        for source_id, connector in data_source_instances.items():
            source_data[source_id] = await connector.get_data()
        
        # Generate targeted responses for each active channel
        for channel_id, service in channel_instances.items():
            if service is None:
                continue
                
            # Example: Create personalized message based on data source insights
            channel_response = {
                "timestamp": base_time.isoformat(),
                "channel": channel_id,
                "scheduled_time": (base_time + timedelta(hours=1)).isoformat(),
                "audience": {
                    "type": "high_value_customers",
                    "attributes": {}
                }
            }
            
            # Customize message based on available data
            if "shopify" in source_data:
                channel_response["audience"]["attributes"]["purchase_history"] = "recent"
                
            if "facebook_page" in source_data:
                channel_response["audience"]["attributes"]["social_engagement"] = "active"
                
            if "google_ads" in source_data:
                channel_response["audience"]["attributes"]["ad_response"] = "positive"
            
            # Generate channel-specific message
            if channel_id == "email":
                channel_response["message"] = f"Special offer based on your recent purchases: {message}"
            elif channel_id == "sms":
                channel_response["message"] = f"Quick deal alert: {message}"
            elif channel_id == "whatsapp":
                channel_response["message"] = f"Exclusive offer for our WhatsApp customers: {message}"
            elif channel_id == "push":
                channel_response["message"] = f"Don't miss out! {message}"
            
            responses.append(channel_response)
        
    except Exception as e:
        print(f"Error generating campaign response: {e}")
        # Return a basic response if there's an error
        responses.append({
            "timestamp": base_time.isoformat(),
            "channel": "email",
            "message": message,
            "scheduled_time": (base_time + timedelta(hours=1)).isoformat(),
            "audience": {"type": "all_customers"}
        })
    
    return responses
    
    return responses