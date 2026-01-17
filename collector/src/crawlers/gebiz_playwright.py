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
from src.api.storage import StorageClient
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
        self.storage_client = StorageClient()
        self.scraped_count = 0
        self.skipped_count = 0
        
    async def run(self):
        """Main execution method with data matching strategy."""
        logger.info("🚀 Starting GeBIZ Hybrid Crawler (Data Matching Strategy)")
        
        # Step 1: Fetch tender metadata from API
        logger.info(f"📡 Fetching construction tenders from data.gov.sg API")
        api_tenders = get_construction_tenders(limit=None)  # Get all
        
        # Create lookup dictionary by tender_no
        api_lookup = {t.get('tender_no'): t for t in api_tenders}
        logger.info(f"   API: {len(api_lookup)} construction tenders")
        
        # Step 2: Scrape web search results
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            logger.info(f"🌐 Browser launched (headless={self.headless})")
            
            try:
                page = await browser.new_page()
                
                # Go to GeBIZ and search for "construction"
                await page.goto("https://www.gebiz.gov.sg/")
                await page.wait_for_load_state("networkidle")
                
                # Perform search
                logger.info("🔍 Searching for 'construction' on GeBIZ...")
                await self.perform_search(page, "construction")
                
                # Scrape all search results (with pagination)
                web_results = await self.scrape_search_results(page)
                logger.info(f"   Web results contents: {len(web_results)} items")
                for w in web_results:
                    logger.info(f"      - {w.get('tender_id', 'NO_ID')}: {w.get('title')}")
                
                # Step 3: Match and merge data
                logger.info("🔗 Matching API data with web results...")
                matched_projects = self.match_and_merge(api_lookup, web_results)
                
                logger.info(f"✅ Matched {len(matched_projects)} projects")
                
                # Step 4: Send to storage
                for project in matched_projects:
                    logger.info(f"   📦 {project.get('tender_id')}: {project.get('title')[:50]}...")
                    success = await self.storage_client.create_project(project)
                    if success:
                        self.scraped_count += 1
                    else:
                        logger.warning(f"Failed to save project {project.get('tender_id')}")
                    
                await page.close()
                
            finally:
                await browser.close()
                logger.info("🌐 Browser closed")
        
        # Summary
        logger.info(f"✅ Crawling complete!")
        logger.info(f"   Scraped: {self.scraped_count}")
        logger.info(f"   Skipped: {self.skipped_count}")
    
    async def perform_search(self, page: Page, keyword: str):
        """
        Perform search on GeBIZ homepage.
        
        Args:
            page: Playwright page
            keyword: Search keyword
        """
        try:
            # Use stable class selectors
            search_input_selector = 'input.subBannerSearchBarAdvanced_INPUT-TEXT'
            go_button_selector = 'input.subBannerSearchBar_BUTTON-GO'
            
            # Wait for search input
            await page.wait_for_selector(search_input_selector, timeout=15000)
            
            # Focus and type
            await page.focus(search_input_selector)
            await page.type(search_input_selector, keyword, delay=100)
            
            # Wait for debounce
            await page.wait_for_timeout(1000)
            
            # Click Go
            await page.click(go_button_selector)
            
            # Wait for results
            try:
                await page.wait_for_load_state('networkidle', timeout=30000)
            except Exception:
                logger.warning("Timeout waiting for networkidle, checking for results anyway...")
            
            await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=60000)
            
            logger.info(f"   Search completed for '{keyword}'")
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            # Take screenshot on failure
            await page.screenshot(path="search_failure.png")
            raise
    
    async def scrape_search_results(self, page: Page) -> List[Dict]:
        """
        Scrape all search results with pagination.
        
        Args:
            page: Playwright page
            
        Returns:
            List of tender dictionaries from web
        """
        results = []
        page_num = 1
        
        while True:
            logger.info(f"   📄 Processing page {page_num}...")
            
            # Get all tender links on current page
            links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
            count = len(links)
            logger.info(f"      Found {count} items")
            
            # Process each item
            for i in range(count):
                # Re-query links (they might change after navigation)
                links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
                if i >= len(links):
                    break
                
                link = links[i]
                
                # Get title from list
                list_title = (await link.text_content()).strip()
                
                # Open in new tab
                try:
                    await link.scroll_into_view_if_needed()
                    
                    # Use Ctrl+Click to open in new tab
                    async with page.context.expect_page() as new_page_info:
                        await link.click(modifiers=['Meta'])  # Cmd+Click on Mac
                    
                    new_page = await new_page_info.value
                    await new_page.wait_for_load_state('networkidle')
                    
                    # Parse detail page
                    item = await self.parse_detail_page(new_page, list_title)
                    if item:
                        results.append(item)
                    
                    await new_page.close()
                    
                except Exception as e:
                    logger.warning(f"Failed to process item {i+1}: {e}")
                    continue
                
                # Small delay
                await page.wait_for_timeout(1000)
            
            # Try to go to next page
            try:
                # Look for Next button more robustly
                # Selector: Input button with value="Next"
                next_btn = await page.query_selector("input[value='Next']")
                
                if next_btn and await next_btn.is_visible() and await next_btn.is_enabled():
                    logger.info("      Clicking Next page...")
                    
                    # Click and wait for network idle AND a change in results
                    # Use a Promise.all to ensure we wait for the action
                    async with page.expect_response(lambda response: response.status == 200, timeout=30000):
                        await next_btn.click()
                    
                    # Wait for results to reload
                    await page.wait_for_timeout(3000) 
                    await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=15000)
                    
                    page_num += 1
                else:
                    logger.info("      No next page button found or it is disabled.")
                    break
            except Exception as e:
                logger.warning(f"      Pagination error: {e}")
                break
            
            # Limit for testing
            if self.limit and len(results) >= self.limit:
                logger.info(f"   Reached limit ({self.limit})")
                break
        
        return results
    
    def match_and_merge(self, api_lookup: Dict, web_results: List[Dict]) -> List[Dict]:
        """
        Match and merge API data with web results.
        
        Args:
            api_lookup: Dictionary of API tenders by tender_no
            web_results: List of web-scraped tenders
            
        Returns:
            List of merged project dictionaries
        """
        matched = []
        
        for web_item in web_results:
            tender_id = web_item.get('tender_id', '')
            
            # Try to find in API by tender_no
            api_item = api_lookup.get(tender_id)
            
            if api_item:
                # Merge data (web takes priority for real-time fields)
                merged = {
                    **web_item,
                    # Add API fields
                    'agency': api_item.get('agency') or web_item.get('agency'),
                    'award_date': api_item.get('award_date'),
                    'supplier_name': api_item.get('supplier_name'),
                    'awarded_amount': api_item.get('awarded_amt'),
                    'data_source': 'web+api'
                }
                logger.debug(f"   ✓ Matched: {tender_id}")
            else:
                # No API match, use web data only
                merged = {
                    **web_item,
                    'data_source': 'web-only'
                }
                logger.debug(f"   ○ Web-only: {tender_id}")
            
            # Category filtering
            category = merged.get('category', '')
            is_construction = any(
                keyword.lower() in category.lower()
                for keyword in self.CONSTRUCTION_CATEGORIES
            )
            
            if is_construction:
                matched.append(merged)
            else:
                # If matched with API but filtered by category logic (unlikely if web search was "construction"),
                # we might still want to keep it if it came from web search
                if tender_id:  # Valid tender
                    matched.append(merged)
                else:
                    self.skipped_count += 1
        
        return matched
    
    async def parse_detail_page(self, page: Page, list_title: str = None) -> Optional[Dict]:
        """
        Parse tender detail page.
        
        Args:
            page: Playwright page
            list_title: Title from list page (for fallback)
            
        Returns:
            ProjectItem dict or None
        """
        item = {
            'source': 'GeBIZ',
            'country': 'SG',
        }
        
        try:
            # 1. Title Strategy: Trust list_title first as it's from the search result user saw
            if list_title:
                item['title'] = list_title
            else:
                # Fallback to page title, but avoid generic headers
                title_els = await page.query_selector_all('.formSectionHeader2_MAIN')
                if title_els:
                    page_title = (await title_els[0].text_content()).strip()
                    if "CONTACT PERSON" not in page_title and "PARTICIPATING" not in page_title:
                        item['title'] = page_title
            
            # 2. Tender ID Strategy: Try specific labels, then aggressive regex
            # Common labels: "Tender No.", "Quotation No.", "Reference No.", "Ref No"
            # Try finding the row that contains these labels
            id_labels = ["Tender No.", "Quotation No.", "Reference No.", "Ref No"]
            
            for label in id_labels:
                # Try sibling cell
                el = await page.query_selector(f'td:has-text("{label}") + td')
                if el:
                    text = (await el.text_content()).strip()
                    if text and len(text) > 5:  # ID should be reasonably long
                        item['tender_id'] = text
                        break
                
                # Try finding label in any cell and getting next cell
                # This handles cases where + td selector might be too strict
                rows = await page.query_selector_all('tr')
                for row in rows:
                    if label in await row.text_content():
                        cells = await row.query_selector_all('td')
                        for i, cell in enumerate(cells):
                            if label in await cell.text_content():
                                if i + 1 < len(cells):
                                    text = (await cells[i+1].text_content()).strip()
                                    if text and len(text) > 5:
                                        item['tender_id'] = text
                                        break
                        if item.get('tender_id'):
                            break
                if item.get('tender_id'):
                    break
            
            # Regex fallback if still no ID - Look for patterns like "BCA..." or "ITT..."
            if not item.get('tender_id'):
                content = await page.content()
                import re
                
                # Pattern: 3+ CAPS letters, followed by numbers/letters, length 8-25
                # e.g. BCA000ETT20300019, ITT/2023/001
                id_patterns = [
                    r'Tender No\.\s*:\s*</td>\s*<td[^>]*>([^<]+)</td>',
                    r'Quotation No\.\s*:\s*</td>\s*<td[^>]*>([^<]+)</td>',
                    r'\b([A-Z]{2,4}\d+[A-Z0-9\-/]+)\b'  # Generic ID pattern
                ]
                
                for pattern in id_patterns:
                    matches = re.findall(pattern, content)
                    for match in matches:
                        # Filter out common false positives
                        if match not in ["SGD", "USD", "EUR"] and len(match) > 6 and any(c.isdigit() for c in match):
                            item['tender_id'] = match
                            break
                    if item.get('tender_id'):
                        break

            # 3. Category
            category_el = await page.query_selector('td:has-text("Category") + td')
            if category_el:
                item['category'] = (await category_el.text_content()).strip()
            
            # 4. Agency
            agency_el = await page.query_selector('td:has-text("Agency") + td, td:has-text("Buyer") + td')
            if agency_el:
                item['agency'] = (await agency_el.text_content()).strip()
            
            # 5. Dates
            pub_date_el = await page.query_selector('td:has-text("Published Date") + td')
            if pub_date_el:
                item['published_date'] = (await pub_date_el.text_content()).strip()
            
            close_date_el = await page.query_selector('td:has-text("Closing Date") + td')
            if close_date_el:
                item['closing_date'] = (await close_date_el.text_content()).strip()
            
            # 6. Description
            desc_el = await page.query_selector('td:has-text("Description") + td')
            if desc_el:
                item['description'] = (await desc_el.text_content()).strip()
            
            return item
            
        except Exception as e:
            logger.error(f"Failed to parse detail page: {e}")
            return None


async def main(headless: bool = True, limit: Optional[int] = None):
    """
    Entry point for CLI execution.
    """
    crawler = GeBIZPlaywrightCrawler(
        headless=headless,
        limit=limit
    )
    
    await crawler.run()



async def main(headless: bool = True, limit: Optional[int] = None):
    """
    Entry point for CLI execution.
    
    Args:
        headless: Run in headless mode
        limit: Limit number of tenders
    """
    crawler = GeBIZPlaywrightCrawler(
        headless=headless,
        limit=limit
    )
    
    await crawler.run()



if __name__ == "__main__":
    asyncio.run(main())
