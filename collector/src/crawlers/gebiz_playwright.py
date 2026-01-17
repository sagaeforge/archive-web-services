"""
GeBIZ Playwright Crawler

Hybrid approach:
1. Fetch construction tender list from data.gov.sg API
2. Scrape detailed information from GeBIZ website using Playwright
3. Send to storage API
"""

import asyncio
import logging
import os
from typing import List, Dict, Optional
from playwright.async_api import async_playwright, Browser, Page
from datetime import datetime

from src.api.datagovsg import get_construction_tenders
from src.items import ProjectItem

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class GeBIZPlaywrightCrawler:
    """Standalone Playwright crawler for GeBIZ tender details."""
    
    # Category keywords for construction filtering
    CONSTRUCTION_CATEGORIES = [
        'Construction',
        'Building',
        'Civil Engineering',
        'Architectural',
        'Renovation',
        'Infrastructure',
        'Road',
        'Bridge',
        'Structural',
        'Demolition',
        'Piling',
        'Concrete',
        'Earthworks',
        'Electrical',
        'Mechanical',
        'Plumbing'
    ]
    
    def __init__(self, headless: bool = True, limit: Optional[int] = None):
        """
        Initialize crawler.
        
        Args:
            headless: Run browser in headless mode
            limit: Limit number of tenders to process (for testing)
        """
        self.headless = headless
        self.limit = limit
        self.storage_api_url = os.getenv("STORAGE_API_URL", "http://localhost:8000/projects/")
        self.scraped_count = 0
        self.skipped_count = 0
        
    async def run(self):
        """Main execution method."""
        logger.info("🚀 Starting GeBIZ Playwright Crawler")
        
        # Step 1: Fetch tender list from API
        logger.info(f"📡 Fetching construction tenders from data.gov.sg (limit={self.limit or 'all'})")
        tenders = get_construction_tenders(limit=self.limit)
        
        if not tenders:
            logger.error("No tenders found from API")
            return
        
        logger.info(f"Found {len(tenders)} construction tenders from API")
        
        # Step 2: Launch browser and scrape details
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            logger.info(f"🌐 Browser launched (headless={self.headless})")
            
            try:
                # Process each tender
                for i, tender in enumerate(tenders, 1):
                    tender_no = tender.get('tender_no')
                    logger.info(f"[{i}/{len(tenders)}] Processing: {tender_no}")
                    
                    try:
                        await self.scrape_tender_detail(browser, tender)
                    except Exception as e:
                        logger.error(f"Failed to scrape {tender_no}: {e}")
                        continue
                    
                    # Small delay between requests
                    await asyncio.sleep(2)
                    
            finally:
                await browser.close()
                logger.info("🌐 Browser closed")
        
        # Summary
        logger.info(f"✅ Crawling complete!")
        logger.info(f"   Scraped: {self.scraped_count}")
        logger.info(f"   Skipped: {self.skipped_count}")
        
    async def scrape_tender_detail(self, browser: Browser, api_tender: Dict):
        """
        Scrape tender detail page.
        
        Args:
            browser: Playwright browser instance
            api_tender: Tender data from API
        """
        tender_no = api_tender.get('tender_no')
        
        # Navigate to tender detail page
        # GeBIZ detail URL pattern (we'll construct this based on tender_no)
        # For now, we'll search and click (this is a placeholder - actual implementation needed)
        
        page = await browser.new_page()
        
        try:
            # Go to opportunities list
            await page.goto("https://www.gebiz.gov.sg/ptn/opportunity/BOListing.xhtml?origin=menu")
            await page.wait_for_load_state("networkidle")
            
            # Search for tender_no in the list
            # This is simplified - actual implementation would need to handle pagination
            tender_links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
            
            found = False
            for link in tender_links:
                text = await link.text_content()
                if tender_no in text:
                    await link.click()
                    await page.wait_for_load_state("networkidle")
                    found = True
                    break
            
            if not found:
                logger.warning(f"Tender {tender_no} not found in list")
                self.skipped_count += 1
                return
            
            # Parse detail page
            item = await self.parse_detail_page(page, api_tender)
            
            if item:
                # Validate construction category
                category = item.get('category', '')
                is_construction = any(
                    keyword.lower() in category.lower() 
                    for keyword in self. CONSTRUCTION_CATEGORIES
                )
                
                if is_construction:
                    logger.info(f"✅ Construction project: {item.get('title')[:50]}...")
                    # TODO: Send to storage API
                    self.scraped_count += 1
                else:
                    logger.info(f"⏭️  Skipped (not construction): {category}")
                    self.skipped_count += 1
            
        finally:
            await page.close()
    
    async def parse_detail_page(self, page: Page, api_tender: Dict) -> Optional[Dict]:
        """
        Parse tender detail page.
        
        Args:
            page: Playwright page
            api_tender: Tender data from API (for merging)
            
        Returns:
            ProjectItem dict or None
        """
        item = {
            'source': 'GeBIZ',
            'country': 'SG',
        }
        
        # Merge API data
        item['tender_id'] = api_tender.get('tender_no')
        item['agency'] = api_tender.get('agency')
        item['award_date'] = api_tender.get('award_date')
        item['supplier_name'] = api_tender.get('supplier_name')
        item['awarded_amount'] = api_tender.get('awarded_amt')
        
        # Scrape additional fields from web page
        try:
            # Title
            title_el = await page.query_selector('.formSectionHeader2_MAIN')
            if title_el:
                item['title'] = (await title_el.text_content()).strip()
            
            # Category
            category_el = await page.query_selector('td:has-text("Category") + td')
            if category_el:
                item['category'] = (await category_el.text_content()).strip()
            
            # Published date
            pub_date_el = await page.query_selector('td:has-text("Published Date") + td')
            if pub_date_el:
                item['published_date'] = (await pub_date_el.text_content()).strip()
            
            # Closing date
            close_date_el = await page.query_selector('td:has-text("Closing Date") + td')
            if close_date_el:
                item['closing_date'] = (await close_date_el.text_content()).strip()
            
            # Description
            desc_el = await page.query_selector('td:has-text("Description") + td')
            if desc_el:
                item['description'] = (await desc_el.text_content()).strip()
            
            return item
            
        except Exception as e:
            logger.error(f"Failed to parse detail page: {e}")
            return None


async def main():
    """Entry point for CLI execution."""
    import argparse
    
    parser = argparse.ArgumentParser(description='GeBIZ Playwright Crawler')
    parser.add_argument('--headless', type=bool, default=True, help='Run in headless mode')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of tenders')
    
    args = parser.parse_args()
    
    crawler = GeBIZPlaywrightCrawler(
        headless=args.headless,
        limit=args.limit
    )
    
    await crawler.run()


if __name__ == "__main__":
    asyncio.run(main())
