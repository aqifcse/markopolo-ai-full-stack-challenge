from abc import ABC, abstractmethod
from typing import Dict, Any
import facebook
from google.ads.googleads.client import GoogleAdsClient
import shopify as shopify_api
from ..core.config import get_settings

settings = get_settings()

class DataSourceConnector(ABC):
    @abstractmethod
    async def connect(self) -> bool:
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        pass
    
    @abstractmethod
    async def get_data(self) -> Dict[str, Any]:
        pass


class FacebookConnector(DataSourceConnector):
    def __init__(self):
        self.graph = None
        
    async def connect(self) -> bool:
        try:
            self.graph = facebook.GraphAPI(access_token=settings.FACEBOOK_ACCESS_TOKEN)
            # Test connection by getting page info
            self.graph.get_object('me')
            return True
        except Exception as e:
            print(f"Facebook connection error: {e}")
            return False
    
    async def disconnect(self) -> bool:
        self.graph = None
        return True
    
    async def get_data(self) -> Dict[str, Any]:
        if not self.graph:
            raise Exception("Not connected to Facebook")
        
        page_data = self.graph.get_object('me', fields='id,name,posts.limit(5)')
        return {
            "page_info": {
                "id": page_data["id"],
                "name": page_data["name"]
            },
            "recent_posts": page_data.get("posts", {}).get("data", [])
        }


class GoogleAdsConnector(DataSourceConnector):
    def __init__(self):
        self.client = None
        
    async def connect(self) -> bool:
        try:
            credentials = {
                "client_id": settings.GOOGLE_ADS_CLIENT_ID,
                "client_secret": settings.GOOGLE_ADS_CLIENT_SECRET,
                "developer_token": settings.GOOGLE_ADS_DEVELOPER_TOKEN,
                "refresh_token": settings.GOOGLE_ADS_REFRESH_TOKEN,
                "use_proto_plus": True
            }
            self.client = GoogleAdsClient.load_from_dict(credentials)
            return True
        except Exception as e:
            print(f"Google Ads connection error: {e}")
            return False
    
    async def disconnect(self) -> bool:
        self.client = None
        return True
    
    async def get_data(self) -> Dict[str, Any]:
        if not self.client:
            raise Exception("Not connected to Google Ads")
        
        # Example: Get campaign performance data
        ga_service = self.client.get_service("GoogleAdsService")
        query = """
            SELECT
                campaign.id,
                campaign.name,
                metrics.impressions,
                metrics.clicks,
                metrics.cost_micros
            FROM campaign
            WHERE segments.date DURING LAST_7_DAYS
        """
        
        response = ga_service.search_stream(customer_id="1234567890", query=query)
        campaigns = []
        
        for batch in response:
            for row in batch.results:
                campaigns.append({
                    "id": row.campaign.id,
                    "name": row.campaign.name,
                    "impressions": row.metrics.impressions,
                    "clicks": row.metrics.clicks,
                    "cost": row.metrics.cost_micros / 1_000_000
                })
        
        return {"campaigns": campaigns}


class ShopifyConnector(DataSourceConnector):
    def __init__(self):
        self.session = None
        
    async def connect(self) -> bool:
        try:
            shop_url = settings.SHOPIFY_SHOP_URL
            token = settings.SHOPIFY_ACCESS_TOKEN
            
            shopify_api.Session.setup(api_key=token, secret=None)
            self.session = shopify_api.Session(shop_url, '2023-07', token)
            shopify_api.ShopifyResource.activate_session(self.session)
            
            # Test connection
            shopify_api.Shop.current()
            return True
        except Exception as e:
            print(f"Shopify connection error: {e}")
            return False
    
    async def disconnect(self) -> bool:
        if self.session:
            shopify_api.ShopifyResource.clear_session()
            self.session = None
        return True
    
    async def get_data(self) -> Dict[str, Any]:
        if not self.session:
            raise Exception("Not connected to Shopify")
        
        # Get recent orders and products
        orders = shopify_api.Order.find(limit=5, status="any")
        products = shopify_api.Product.find(limit=5)
        
        return {
            "recent_orders": [order.to_dict() for order in orders],
            "recent_products": [product.to_dict() for product in products]
        }


# Factory for creating data source connectors
class DataSourceFactory:
    @staticmethod
    def get_connector(source_type: str) -> DataSourceConnector:
        if source_type == "facebook_page":
            return FacebookConnector()
        elif source_type == "google_ads":
            return GoogleAdsConnector()
        elif source_type == "shopify":
            return ShopifyConnector()
        else:
            raise ValueError(f"Unknown data source type: {source_type}")