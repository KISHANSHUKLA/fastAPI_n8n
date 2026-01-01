import requests
import logging
from typing import Dict, Any, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class N8nService:
    def __init__(self):
        self.base_url = settings.N8N_WEBHOOK_URL.rstrip('/')
        
    def trigger_workflow(self, workflow_path: str, payload: Dict[str, Any], method: str = "POST") -> Dict[str, Any]:
        """
        Trigger an n8n workflow via webhook.
        
        Args:
            workflow_path: The path of the webhook (e.g. "process-document" or "ping")
            payload: Data to send (JSON body for POST, query params for GET)
            method: HTTP method ("POST" or "GET"), defaults to "POST"
            
        Returns:
            Dict: Dictionary containing 'status' (int) and 'data' (Any)
        """
        url = f"{self.base_url}/{workflow_path}"
        
        try:
            logger.info(f"Triggering n8n workflow at {url} ({method}) with payload keys: {list(payload.keys())}")
            
            if method.upper() == "GET":
                response = requests.get(url, params=payload, timeout=10)
            else:
                response = requests.post(url, json=payload, timeout=10)
            
            try:
                data = response.json()
            except ValueError:
                data = response.text
                
            logger.info(f"n8n workflow response: {response.status_code}")
            return {"status": response.status_code, "data": data}
                
        except requests.RequestException as e:
            logger.error(f"Exception triggering n8n workflow: {str(e)}")
            return {"status": 500, "data": str(e)}

# Global instance
n8n_service = N8nService()
