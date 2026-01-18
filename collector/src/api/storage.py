"""
Storage API Client for Collector.
"""

import math
from typing import List, Dict, Any, Optional
import httpx
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class StorageClient:
    """Client for Storage API."""
    
    def __init__(self, base_url: str = "http://localhost:8001"):
        self.base_url = base_url.rstrip('/')
        self.headers = {"Content-Type": "application/json"}
        
    async def create_project(self, project_data: Dict[str, Any]) -> bool:
        """
        Send project data to Storage API.
        
        Args:
            project_data: Project item dictionary
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.base_url}/projects/"
        
        # Clean data before sending
        cleaned_data = self._clean_data(project_data)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url, 
                    json=cleaned_data, 
                    headers=self.headers,
                    timeout=10.0
                )
                
                if response.status_code in (200, 201):
                    logger.info(f"✅ Saved project: {cleaned_data.get('tender_id')}")
                    return True
                elif response.status_code == 409:
                    logger.info(f"ℹ️  Project already exists: {cleaned_data.get('tender_id')}")
                    return True
                else:
                    logger.error(f"❌ Failed to save project: {response.text}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Storage API error: {e}")
            return False
            
    def _clean_data(self, data: Dict) -> Dict:
        """Clean and format data for API."""
        cleaned = data.copy()
        
        # Map tender_id to project_id as required by API
        if 'tender_id' in cleaned and 'project_id' not in cleaned:
            cleaned['project_id'] = cleaned['tender_id']
        
        # Ensure numeric fields are numbers
        if 'awarded_amount' in cleaned and isinstance(cleaned['awarded_amount'], str):
            try:
                # Remove currency symbols and commas
                amt = cleaned['awarded_amount'].replace('S$', '').replace('$', '').replace(',', '').strip()
                cleaned['awarded_amount'] = float(amt) if amt else None
            except:
                cleaned['awarded_amount'] = None

        # Clean NaN values
        for k, v in cleaned.items():
            if isinstance(v, float) and math.isnan(v):
                cleaned[k] = None
                
        return cleaned
