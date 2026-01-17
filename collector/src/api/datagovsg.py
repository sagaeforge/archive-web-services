"""
data.gov.sg API client for GeBIZ tender data.

This module provides a client for fetching GeBIZ tender information
from data.gov.sg's open data API.
"""

import requests
import urllib.parse
import json
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class DataGovSGClient:
    """Client for data.gov.sg GeBIZ API."""
    
    DATASET_ID = "d_acde1106003906a75c3fa052592f2fcb"
    BASE_URL = "https://data.gov.sg/api/action/datastore_search"
    
    def __init__(self):
        self.session = requests.Session()
        
    def fetch_tenders(
        self,
        keyword: Optional[str] = None,
        limit: int = 1000,
        offset: int = 0,
        filters: Optional[Dict] = None,
        sort: Optional[str] = None
    ) -> List[Dict]:
        """
        Fetch tenders from data.gov.sg API.
        
        Args:
            keyword: Search keyword (searches in tender_description)
            limit: Maximum number of results
            offset: Pagination offset
            filters: Additional filters (field: value)
            sort: Sort specification (e.g., "award_date desc")
            
        Returns:
            List of tender dictionaries
        """
        # Build filters
        api_filters = filters or {}
        
        if keyword:
            # Search in tender_description field
            api_filters["tender_description"] = {
                "type": "ILIKE",
                "value": f"%{keyword}%"
            }
        
        # Encode filters
        filters_encoded = urllib.parse.quote(json.dumps(api_filters)) if api_filters else ""
        
        # Build URL
        url = f"{self.BASE_URL}?resource_id={self.DATASET_ID}"
        if filters_encoded:
            url += f"&filters={filters_encoded}"
        if sort:
            url += f"&sort={sort}"
        url += f"&limit={limit}&offset={offset}"
        
        logger.info(f"Fetching tenders: keyword='{keyword}', limit={limit}, offset={offset}")
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if not data.get("success"):
                logger.error(f"API returned success=false: {data}")
                return []
            
            records = data.get("result", {}).get("records", [])
            total = data.get("result", {}).get("total", 0)
            
            logger.info(f"Fetched {len(records)} records (total available: {total})")
            
            return records
            
        except requests.RequestException as e:
            logger.error(f"API request failed: {e}")
            return []
    
    def fetch_construction_tenders(self, limit: int = 1000) -> List[Dict]:
        """
        Fetch construction-related tenders.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of construction tender dictionaries
        """
        return self.fetch_tenders(keyword="construction", limit=limit)
    
    def fetch_all_construction_tenders(self) -> List[Dict]:
        """
        Fetch ALL construction tenders with automatic pagination.
        
        Returns:
            Complete list of all construction tenders
        """
        all_tenders = []
        offset = 0
        limit = 100  # API page size
        
        while True:
            batch = self.fetch_tenders(
                keyword="construction",
                limit=limit,
                offset=offset
            )
            
            if not batch:
                break
                
            all_tenders.extend(batch)
            
            if len(batch) < limit:
                # Last page
                break
                
            offset += limit
            logger.info(f"Fetched {len(all_tenders)} tenders so far...")
        
        logger.info(f"Total construction tenders fetched: {len(all_tenders)}")
        return all_tenders


# Convenience function
def get_construction_tenders(limit: Optional[int] = None) -> List[Dict]:
    """
    Get construction tenders from data.gov.sg.
    
    Args:
        limit: Max results. If None, fetches all.
        
    Returns:
        List of tender dictionaries with fields:
        - tender_no
        - tender_description
        - agency
        - award_date
        - tender_detail_status
        - supplier_name
        - awarded_amt
    """
    client = DataGovSGClient()
    
    if limit is None:
        return client.fetch_all_construction_tenders()
    else:
        return client.fetch_construction_tenders(limit=limit)
