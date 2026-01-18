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
from src.crawlers.base_crawler import BaseCrawler
from src.items import ProjectItem

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class GeBIZCrawler(BaseCrawler):
    """GeBIZ-specific crawler implementation."""
    
    # Procurement Categories for GeBIZ Advanced Search
    # Based on GeBIZ's Construction category hierarchy
    PROCUREMENT_CATEGORIES = [
        'Construction'  # Main category that includes all subcategories
    ]
    
    # Optional: Specific subcategories if needed for finer control
    # CONSTRUCTION_SUBCATEGORIES = [
    #     'Asphalt Works & Road Marking',
    #     'Civil Engineering',
    #     'Concrete Products & Repairs',
    #     'Demolition',
    #     'General Building & Minor Construction Works',
    #     'Piling',
    #     'Renovation Supplies & Services',
    #     # ... add more as needed
    # ]
    
    # API Keywords for data.gov.sg (still useful for API filtering)
    API_KEYWORDS = [
        'Construction',
        'Building',
        'Civil Engineering',
        'Infrastructure',
        'Renovation'
    ]
    
    def __init__(
        self,
        headless: bool = True,
        limit: Optional[int] = None,
        dry_run: bool = False,
        max_concurrent_pages: int = 1
    ):
        """
        Initialize GeBIZ crawler.
        
        Args:
            headless: Run browser in headless mode
            limit: Limit number of tenders to process
            dry_run: Skip storage operations
            max_concurrent_pages: Maximum concurrent pages (GeBIZ allows only 1)
        """
        super().__init__(
            source='GeBIZ',
            headless=headless,
            limit=limit,
            dry_run=dry_run,
            max_concurrent_pages=max_concurrent_pages
        )
        
        # GeBIZ-specific statistics
        self.api_tender_count = 0
        self.web_result_count = 0
        self.matched_count = 0
    
    def fetch_api_data(self) -> Dict[str, Dict]:
        """
        Fetch tender data from data.gov.sg API.
        
        Returns:
            Dictionary mapping tender_no to tender data
        """
        logger.info(f"📡 Fetching construction tenders from data.gov.sg API")
        logger.info(f"📡 Using {len(self.API_KEYWORDS)} keywords")
        
        api_tenders = get_construction_tenders(keywords=self.API_KEYWORDS, limit=None)
        api_lookup = {t.get('tender_no'): t for t in api_tenders}
        
        self.api_tender_count = len(api_lookup)
        logger.info(f"   API: {self.api_tender_count} construction tenders")
        
        return api_lookup
    
    async def scrape_web_data(self, browser: Browser) -> List[ProjectItem]:
        """
        Scrape web search results using provided browser.
        
        Args:
            browser: Playwright browser instance
            
        Returns:
            List of ProjectItem from web scraping
        """
        all_web_results = {}  # Deduplication map: id -> project
        page = await browser.new_page()
        
        try:
            # Use Advanced Search with Procurement Category = Construction
            logger.info(f"🔍 Using Advanced Search with Procurement Category: Construction")
            
            # Navigate to GeBIZ Advanced Search
            await page.goto("https://www.gebiz.gov.sg/")
            await page.wait_for_load_state("networkidle")
            
            # Click Advanced Search link
            logger.info(f"   → Opening Advanced Search...")
            try:
                # Try specific class first, then text fallback
                advanced_search_link = await page.query_selector('a.subBannerSearchBar_SEARCH-LINK')
                if not advanced_search_link:
                    advanced_search_link = await page.query_selector('a:has-text("Advanced Search")')
                
                if advanced_search_link:
                    await advanced_search_link.click()
                    await page.wait_for_load_state("networkidle")
                else:
                    raise Exception("Advanced Search link not found")
            except Exception as e:
                logger.warning(f"   ⚠️  Could not enter Advanced Search: {e}")
                # Fallback to basic search
                await self.perform_basic_search(page, "Construction")
                web_results = await self.scrape_search_results(page, max_items=self.limit)
                self.web_result_count = len(web_results)
                return web_results
            
            # Select Procurement Category: Construction
            logger.info(f"   → Selecting Procurement Category: Construction...")
            try:
                # 1. Click Procurement Category dropdown button
                # Selector: Input button next to "Procurement Category" label
                # Note: The label text is inside a span, so we use contains(., ...) instead of text()=...
                category_btn = await page.wait_for_selector(
                    '//label[contains(., "Procurement Category")]/following::input[contains(@class, "selectManyMenu_BUTTON")][1]', 
                    state='visible', 
                    timeout=10000
                )
                await category_btn.click()
                
                # 2. Wait for dropdown list
                await page.wait_for_timeout(1000)
                
                # 3. Direct click on Construction Group Checkbox (Do NOT filter, as filtering hides the group checkbox)
                await page.evaluate("""
                    () => {
                        // Find the specific construction group checkbox by ID pattern
                        const checkboxes = Array.from(document.querySelectorAll('input[type="checkbox"]'));
                        // Look for ID containing 'GroupOption_Construction'
                        let target = checkboxes.find(c => c.id && c.id.includes('GroupOption_Construction'));
                        
                        if (target) {
                            if (!target.checked) {
                                target.click();
                            }
                        } else {
                             // Fallback: Find by label text if ID changed
                            const labels = Array.from(document.querySelectorAll('label'));
                            const label = labels.find(l => l.textContent.trim() === 'Construction');
                            if (label) {
                                target = document.getElementById(label.getAttribute('for'));
                                if (target && !target.checked) target.click();
                            }
                            
                            if (!target) throw new Error('Construction group checkbox not found (Direct access)');
                        }
                    }
                """)
                
                logger.info("      Selected 'Construction' group (Directly)")
                
                # 4. Close dropdown (click label to close)
                await page.click('label:has-text("Procurement Category")')
                await page.wait_for_timeout(500)
                
                # 6. Click Search Button
                logger.info(f"   → Submitting search...")
                search_btn = await page.wait_for_selector('input[id$="buttonSearch"]', state='visible', timeout=5000)
                await search_btn.click()
                await page.wait_for_load_state("networkidle")
                
            except Exception as e:
                logger.error(f"   ❌ Failed to use Advanced Search: {e}")
                logger.info(f"   → Falling back to basic search...")
                await page.goto("https://www.gebiz.gov.sg/")
                await page.wait_for_load_state("networkidle")
                await self.perform_basic_search(page, "Construction")
            
            # --- 1. Scrape OPEN tenders ---
            logger.info(f"   [OPEN] Scraping tenders...")
            open_results = await self.scrape_search_results(page, max_items=self.limit, origin_status='Open')
            
            # Deduplicate and Add Open Results
            new_open = 0
            for item in open_results:
                key = item.external_reference_id or item.title
                if key and key not in all_web_results:
                    all_web_results[key] = item
                    new_open += 1
            logger.info(f"      Found {len(open_results)} OPEN items ({new_open} new)")

            # Check limit
            if self.limit and len(all_web_results) >= self.limit:
                web_results = list(all_web_results.values())
                self.web_result_count = len(web_results)
                return web_results

            # --- 2. Scrape CLOSED tenders ---
            logger.info(f"   [CLOSED] Switching to Closed tab...")
            
            # Capture first item text to detect change
            first_ref = ""
            current_links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
            if current_links:
                first_ref = (await current_links[0].text_content()).strip()

            # Click "Closed" tab
            closed_tab = await page.query_selector("input.formTabBar_TAB-BUTTON[value^='Closed']")
            if not closed_tab:
                 closed_tab = await page.query_selector('input[value^="Closed"]')
            
            if closed_tab:
                await closed_tab.click()
                
                # Wait for content change
                try:
                    if first_ref:
                        await page.wait_for_function(
                            "(old_title) => {"
                            "  const el = document.querySelector('a.commandLink_TITLE-BLUE');"
                            "  return el && el.innerText.trim() !== old_title;"
                            "}",
                            arg=first_ref,
                            timeout=10000 
                        )
                    else:
                        await page.wait_for_load_state('networkidle')
                        await page.wait_for_timeout(2000)
                except Exception:
                    logger.warning("      Timeout waiting for Closed tab load")
                
                # Scrape Closed Results
                current_limit = self.limit - len(all_web_results) if self.limit else None
                logger.info(f"   [CLOSED] Scraping tenders...")
                closed_results = await self.scrape_search_results(page, max_items=current_limit, origin_status='Closed')
                
                # Deduplicate and Add Closed Results
                new_closed = 0
                for item in closed_results:
                    key = item.external_reference_id or item.title
                    if key and key not in all_web_results:
                        all_web_results[key] = item
                        new_closed += 1
                logger.info(f"      Found {len(closed_results)} CLOSED items ({new_closed} new)")

            else:
                logger.warning("      Could not find 'Closed' tab")
            
            web_results = list(all_web_results.values())
            self.web_result_count = len(web_results)
            
            return web_results
            
        finally:
            await page.close()
    
    async def perform_basic_search(self, page: Page, keyword: str):
        """
        Perform basic keyword search on GeBIZ homepage (fallback method).
        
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
            
            # Check if results exist (with timeout)
            try:
                await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=10000)
                logger.info(f"   Search completed for '{keyword}'")
            except Exception:
                # No results found - check for "No records found" message
                no_results = await page.query_selector('text="No records found"')
                if no_results or not await page.query_selector('a.commandLink_TITLE-BLUE'):
                    logger.warning(f"   ⚠️  No results found for '{keyword}'")
                    return  # Exit gracefully
                else:
                    logger.error(f"Search failed: Could not find results or error message")
                    await page.screenshot(path="search_failure.png")
                    raise
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            # Take screenshot on failure
            await page.screenshot(path="search_failure.png")
            raise
    
    async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
        """
        Main scraping logic for GeBIZ.
        Combines API data with web scraping.
        
        Args:
            browser: Playwright browser instance provided by BaseCrawler
            
        Returns:
            List of matched and merged ProjectItem objects
        """
        # Step 1: Fetch API data (no browser needed)
        api_lookup = self.fetch_api_data()
        
        # Step 2: Scrape web data (using provided browser)
        web_results = await self.scrape_web_data(browser)
        logger.info(f"   Total unique web results: {len(web_results)} items")
        
        # Step 3: Match and merge
        logger.info("🔗 Matching API data with web results...")
        matched_projects = self.match_and_merge(api_lookup, web_results)
        
        self.matched_count = len(matched_projects)
        logger.info(f"✅ Matched {self.matched_count} projects")
        
        return matched_projects
    
    def print_summary(self, projects: Optional[List[ProjectItem]] = None):
        """Print GeBIZ-specific summary with additional statistics."""
        logger.info(f"🎉 Crawling Session Complete!")
        logger.info(f"   📊 Statistics:")
        logger.info(f"      - API Tenders Fetched: {self.api_tender_count}")
        logger.info(f"      - Web Search Results: {self.web_result_count}")
        logger.info(f"      - Matched/Processed: {self.matched_count}")
        logger.info(f"      - Successfully Saved: {self.scraped_count}")
        logger.info(f"      - Skipped: {self.skipped_count}")

    
    async def scrape_search_results(self, page: Page, max_items: Optional[int] = None, origin_status: str = 'Open') -> List[ProjectItem]:
        """
        Scrape all search results with pagination.
        
        Args:
            page: Playwright page
            max_items: Maximum items to scrape (overrides self.limit if strictly lower)
            
        Returns:
            List of ProjectItem objects
        """
        results = []
        page_num = 1
        
        # Determine actual limit
        limit = max_items if max_items is not None else self.limit
        
        while True:
            logger.info(f"   📄 Processing page {page_num}...")
            
            # Get all tender links on current page
            links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
            count = len(links)
            
            if count == 0:
                logger.warning(f"      ⚠️  No items found on page {page_num}")
                break
            
            logger.info(f"      Found {count} items")
            
            # Process each item
            for i in range(count):
                # Check limit
                if limit and len(results) >= limit:
                    logger.info(f"   ✅ Reached limit ({limit})")
                    return results

                # Re-query links (they might change after navigation)
                links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
                if i >= len(links):
                    break
                
                link = links[i]
                
                # Get title from list
                list_title = (await link.text_content()).strip()
                logger.info(f"      [{i+1}/{count}] Processing: {list_title[:60]}...")
                
                # Open in new tab
                try:
                    logger.debug(f"         → Scrolling to item...")
                    await link.scroll_into_view_if_needed()
                    
                    logger.debug(f"         → Opening detail page...")
                    # Use Ctrl+Click to open in new tab
                    async with page.context.expect_page() as new_page_info:
                        await link.click(modifiers=['Meta'])  # Cmd+Click on Mac
                    
                    new_page = await new_page_info.value
                    logger.debug(f"         → Waiting for page load...")
                    await new_page.wait_for_load_state('networkidle')
                    
                    # Parse detail page
                    logger.debug(f"         → Parsing detail page...")
                    item = await self.parse_detail_page(new_page, list_title, origin_status=origin_status)
                    if item:
                        results.append(item)
                        logger.info(f"         ✅ Extracted: {item.tender_id or 'N/A'}")
                    else:
                        logger.warning(f"         ⚠️  Failed to extract data")
                    
                    await new_page.close()
                    
                except Exception as e:
                    logger.warning(f"         ❌ Failed to process item {i+1}: {e}")
                    continue
                
                # Small delay
                await page.wait_for_timeout(1000)
            
            # Try to go to next page
            try:
                # Look for Next button more robustly
                # Selector: Input button with value="Next"
                logger.debug(f"      → Checking for Next page button...")
                next_btn = await page.query_selector("input[value='Next']")
                
                if next_btn and await next_btn.is_visible() and await next_btn.is_enabled():
                    logger.info(f"      ➡️  Navigating to page {page_num + 1}...")
                    
                    # Capture current first item to verify page transition
                    first_ref = ""
                    current_links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
                    if current_links:
                        first_ref = (await current_links[0].text_content()).strip()
                    
                    # Click Next
                    await next_btn.click()
                    
                    # Wait for the first item title to change (indicating new page loaded)
                    # This is crucial for JSF/AJAX sites where URL doesn't change
                    try:
                        logger.debug(f"         → Waiting for page transition...")
                        if first_ref:
                            await page.wait_for_function(
                                "(old_title) => {"
                                "  const el = document.querySelector('a.commandLink_TITLE-BLUE');"
                                "  return el && el.innerText.trim() !== old_title;"
                                "}",
                                arg=first_ref,
                                timeout=45000  # Generous timeout for slow govt sites
                            )
                            logger.debug(f"         ✅ Page transition detected")
                        else:
                            await page.wait_for_timeout(5000)
                            
                    except Exception as e:
                        logger.warning(f"         ⚠️  Timeout waiting for page change: {e}")
                        # If timeout, we might have stayed on same page or it's just very slow.
                        # We continue and see if we find new links.
                    
                    # Extra buffer for stability
                    await page.wait_for_timeout(2000)
                    
                    page_num += 1
                else:
                    logger.info(f"      ✅ No more pages (reached end)")
                    break
            except Exception as e:
                logger.warning(f"      ❌ Pagination error: {e}")
                break
            
            # Limit for testing
            if limit and len(results) >= limit:
                logger.info(f"   Reached limit ({limit})")
                break
        
        return results
    
    def match_and_merge(self, api_lookup: Dict, web_results: List[ProjectItem]) -> List[ProjectItem]:
        """
        Match and merge API data with web results.
        
        Args:
            api_lookup: Dictionary of API tenders by tender_no
            web_results: List of web-scraped tenders
            
        Returns:
            List of merged ProjectItem objects
        """
        matched = []
        
        for web_item in web_results:
            tender_id = web_item.tender_id
            
            # Try to find in API by tender_no
            api_item = api_lookup.get(tender_id)
            
            if api_item:
                # Merge data (enrich web item with API data)
                if not web_item.agency and api_item.get('agency'):
                    web_item.agency = api_item.get('agency')
                
                if not web_item.award_date and api_item.get('award_date'):
                    web_item.award_date = api_item.get('award_date')
                
                if not web_item.supplier_name and api_item.get('supplier_name'):
                    web_item.supplier_name = api_item.get('supplier_name')
                    if not web_item.contractor:
                        web_item.contractor = api_item.get('supplier_name')
                
                if not web_item.awarded_amount and api_item.get('awarded_amt'):
                    web_item.awarded_amount = api_item.get('awarded_amt')
                
                # Use API status if available
                if api_item.get('tender_detail_status') == 'Awarded':
                    web_item.status = 'Awarded'
                    web_item.tender_detail.opportunity_status = 'Closed'
                    
                web_item.data_source = 'web+api'
                logger.debug(f"   ✓ Matched: {tender_id}")
            else:
                # No API match, use web data only
                web_item.data_source = 'web-only'
                logger.debug(f"   ○ Web-only: {tender_id}")
            
            # Category filtering
            category = web_item.category or ''
            is_construction = any(
                keyword.lower() in category.lower()
                for keyword in self.API_KEYWORDS
            )
            
            if is_construction:
                matched.append(web_item)
            else:
                # If matched with API but filtered by category logic (unlikely if web search was "construction"),
                # we might still want to keep it if it came from web search
                if tender_id:  # Valid tender
                    matched.append(web_item)
                else:
                    self.skipped_count += 1
        
        return matched
    
    def parse_date(self, date_str: str) -> Optional[str]:
        """
        Parse date string to ISO format or return generic string.
        Handles 'DD Mon YYYY' (e.g. 01 Dec 2025).
        """
        if not date_str:
            return None
        try:
            # Try to parse standard GeBIZ format: 01 Dec 2025
            dt = datetime.strptime(date_str, "%d %b %Y")
            return dt.isoformat()
        except ValueError:
            try:
                # Try format with time: 13 Feb 2026 04:00PM
                dt = datetime.strptime(date_str, "%d %b %Y %I:%M%p")
                return dt.isoformat()
            except ValueError:
                return date_str

    async def parse_detail_page(self, page: Page, list_title: str = None, origin_status: str = 'Open') -> Optional[ProjectItem]:
        """
        Parse tender detail page.
        
        Args:
            page: Playwright page
            list_title: Title from list page (for fallback)
            origin_status: 'Open' or 'Closed' based on the tab we are scraping from
            
        Returns:
            ProjectItem object or None
        """
        # Instantiate Pydantic model
        item = ProjectItem(
            source='GeBIZ',
            country='SG'
        )
        
        try:
            # Wait for content to render
            await page.wait_for_load_state('domcontentloaded')
            await page.wait_for_timeout(2000)

            # 1. Title Strategy
            if list_title:
                item.title = list_title
            else:
                title_els = await page.query_selector_all('.formSectionHeader2_MAIN')
                if title_els:
                    page_title = (await title_els[0].text_content()).strip()
                    if "CONTACT PERSON" not in page_title and "PARTICIPATING" not in page_title:
                        item.title = page_title

            # 2. Tender ID Strategy (External Reference ID)
            id_labels = ["Tender No.", "Quotation No.", "Reference No.", "Ref No"]
            
            for label in id_labels:
                el = await page.query_selector(f'td:has-text("{label}") + td')
                if el:
                    text = (await el.text_content()).strip()
                    if text and len(text) > 5:
                        item.external_reference_id = text
                        item.tender_id = text # Alias
                        break
                
                rows = await page.query_selector_all('tr')
                for row in rows:
                    if label in await row.text_content():
                        cells = await row.query_selector_all('td')
                        for i, cell in enumerate(cells):
                            if label in await cell.text_content():
                                if i + 1 < len(cells):
                                    text = (await cells[i+1].text_content()).strip()
                                    if text and len(text) > 5:
                                        item.external_reference_id = text
                                        item.tender_id = text
                                        break
                        if item.external_reference_id:
                            break
                if item.external_reference_id:
                    break
            
            # Regex fallback
            if not item.external_reference_id:
                content = await page.content()
                import re
                id_patterns = [
                    r'Tender No\.\s*:\s*</td>\s*<td[^>]*>([^<]+)</td>',
                    r'Quotation No\.\s*:\s*</td>\s*<td[^>]*>([^<]+)</td>',
                    r'\b([A-Z]{2,4}\d+[A-Z0-9\-/]+)\b'
                ]
                for pattern in id_patterns:
                    matches = re.findall(pattern, content)
                    for match in matches:
                        if match not in ["SGD", "USD", "EUR"] and len(match) > 6 and any(c.isdigit() for c in match):
                            item.external_reference_id = match
                            item.tender_id = match
                            break
                    if item.external_reference_id:
                        break

            # 3. Category
            # Try multiple text variations
            category_el = await page.query_selector('td:has-text("Procurement Category") + td')
            if not category_el:
                category_el = await page.query_selector('td:has-text("Category") + td')
            if category_el:
                item.category = (await category_el.text_content()).strip()
            
            # 4. Agency / Client
            # Try simple TD selectors first, they are often more robust for this table structure
            agency_el = await page.query_selector('td:has-text("Agency") + td')
            if not agency_el:
                agency_el = await page.query_selector('td:has-text("Buyer") + td')
            
            if agency_el:
                item.client = (await agency_el.text_content()).strip()
                item.agency = item.client
            
            # 5. Dates (Moved to TenderDetail)
            # Published Date
            pub_date_el = await page.query_selector('td:has-text("Published") + td')
            if pub_date_el:
                item.tender_detail.published_date = self.parse_date((await pub_date_el.text_content()).strip())
            
            # Closing Date
            # Use JS to find text containing "Closing" and get value, handling generic table structures
            close_date_text = await page.evaluate("""() => {
                 const cells = Array.from(document.querySelectorAll('td'));
                 // Look for cell containing "Closing Date" or "Closing On"
                 const label = cells.find(c => c.innerText.includes('Closing Date') || c.innerText.includes('Closing On'));
                 if (label && label.nextElementSibling) {
                     return label.nextElementSibling.innerText.trim();
                 }
                 return null;
            }""")

            if close_date_text:
                item.tender_detail.closing_date = self.parse_date(close_date_text)
            else:
                 # Try status box as fallback
                 status_text = await page.evaluate("""() => {
                     const divs = Array.from(document.querySelectorAll('div'));
                     const statusDiv = divs.find(d => d.innerText.includes('Closing on') || d.innerText.includes('Closed on'));
                     if (statusDiv) {
                        const match = statusDiv.innerText.match(/(?:Closing on|Closed on)\\s+(.*)/i);
                        return match ? match[1].trim() : null;
                     }
                     return null;
                }""")
                 if status_text:
                      item.tender_detail.closing_date = self.parse_date(status_text)
            
            # 6. Description
            # GeBIZ often uses the Title as the main description.
            # But let's check for "Description" label just in case.
            desc_text = await page.evaluate("""() => {
                const labels = Array.from(document.querySelectorAll('label'));
                const el = labels.find(l => l.innerText.trim() === 'Description' || l.innerText.includes('Description of Work'));
                if (el) {
                    const parentTd = el.closest('td');
                    if (parentTd && parentTd.nextElementSibling) {
                        return parentTd.nextElementSibling.innerText.trim();
                    }
                }
                return null;
            }""")
            
            if desc_text:
                item.description = desc_text
            else:
                # Fallback to title if no explicit description
                item.description = item.title
                
            # 7. Consultant (Contact Person)
            # Strategy: Look for names (capitalized) in "outputText_TITLE-BLACK" that are NOT the project title.
            consultants = []
            black_titles = await page.query_selector_all('.outputText_TITLE-BLACK')
            
            for el in black_titles:
                text = (await el.text_content()).strip()
                # Filter out the main title (if it appears in this class) and empty strings
                if text and text != item.title and len(text) < 50:
                     # Heuristic: Names usually don't have digits
                     if not any(char.isdigit() for char in text):
                         consultants.append(text)
            
            # Deduplicate
            consultants = list(dict.fromkeys(consultants))  # Preserve order
            
            if consultants:
                item.consultant = ", ".join(consultants[:2]) # Top 2 contacts

            # 8. Award Details (Award Date, Value, Contractor)
            award_section = await page.query_selector('text="Award Notice"') or await page.query_selector('text="Tender Award"')
            
            if award_section:
                item.status = 'Awarded' # Asset Status
                item.tender_detail.opportunity_status = 'Closed' # Bidding Status
                
                # Contractor
                supplier_el = await page.query_selector('td:has-text("Supplier Name") + td')
                if supplier_el:
                    item.contractor = (await supplier_el.text_content()).strip()
                    item.supplier_name = item.contractor
                
                # Amount
                # Labels: "Total Awarded Value" or "Awarded Value"
                amount_el = await page.query_selector('td:has-text("Total Awarded Value") + td')
                if not amount_el:
                     amount_el = await page.query_selector('td:has-text("Awarded Value") + td')
                if not amount_el:
                     amount_el = await page.query_selector('td:has-text("Awarded Amount") + td')
                
                if amount_el:
                    val = (await amount_el.text_content()).strip()
                    item.awarded_amount = val
                    if not item.value:
                        item.value = val 
                    
                # Award Date
                award_date_el = await page.query_selector('td:has-text("Awarded Date") + td')
                if award_date_el:
                    item.award_date = self.parse_date((await award_date_el.text_content()).strip())

            else:
                # Infer status if not awarded
                # Use origin_status (Open/Closed tab) as primary indicator
                if origin_status == 'Open':
                    item.tender_detail.opportunity_status = 'Open'
                    item.status = 'Open'
                elif origin_status == 'Closed':
                     item.tender_detail.opportunity_status = 'Closed'
                     item.status = 'Pending Award' # Assumed if not in Awarded block
                else:
                    # Fallback logic
                    status_text = await page.evaluate("""() => {
                         const divs = Array.from(document.querySelectorAll('div'));
                         const statusDiv = divs.find(d => d.innerText.includes('Closing on') || d.innerText.includes('Closed'));
                         return statusDiv ? statusDiv.innerText : null;
                    }""")
                    
                    if status_text and "Closed" in status_text:
                         item.tender_detail.opportunity_status = 'Closed' 
                         item.status = 'Pending Award' 
                    else:
                         item.tender_detail.opportunity_status = 'Open'
                         item.status = 'Open'

            # --- Extract Award Details (if available) ---
            # --- Extract Award Details (if available) ---
            # "Closed" tenders often have an "Award" tab (e.g. "Award (1)")
            try:
                award_tab = await page.query_selector("input.formTabBar_TAB-BUTTON[value^='Award']")
                if award_tab:
                    # Click Award tab
                    logger.info(f"       Found Award tab, clicking...")
                    await award_tab.click()
                    
                    # Wait for Award info to load (look for 'Awarded To' or 'Awarded Date')
                    try:
                        await page.wait_for_selector("text=Awarded To", timeout=5000)
                    except:
                        await page.wait_for_load_state('networkidle')

    
                    # 1. Awarded Date
                    award_date_el = await page.query_selector("text=Awarded Date")
                    if award_date_el:
                        award_date_text = await page.evaluate("""() => {
                            const labels = Array.from(document.querySelectorAll('span, label, div'));
                            const el = labels.find(l => l.innerText.trim() === 'Awarded Date');
                            if (el) {
                                 const row = el.closest('.row');
                                 if (row) {
                                     const valDiv = row.querySelector('.formOutputText_VALUE-DIV');
                                     return valDiv ? valDiv.innerText.trim() : null;
                                 }
                            }
                            return null;
                        }""")
                        if award_date_text:
                            item.award_date = self.parse_date(award_date_text)

                    # 2. Total Awarded Value
                    value_text = await page.evaluate("""() => {
                        const labels = Array.from(document.querySelectorAll('span, label, div'));
                        const el = labels.find(l => l.innerText.includes('Total Awarded Value'));
                        if (el) {
                             const row = el.closest('.row');
                             if (row) {
                                 const valDiv = row.querySelector('.formOutputText_VALUE-DIV');
                                 return valDiv ? valDiv.innerText.trim() : null;
                             }
                        }
                        return null;
                    }""")
                    if value_text:
                        item.awarded_amount = value_text
                        if not item.value:
                            item.value = value_text # Populate main value field too

                    # 3. Awarded To (Contractor)
                    contractor_text = await page.evaluate("""() => {
                        const labels = Array.from(document.querySelectorAll('span, label, div, h1, h2, h3, h4'));
                        const el = labels.find(l => l.innerText.trim() === 'Awarded to');
                        if (el) {
                             let next = el.nextElementSibling;
                             while(next && !next.innerText.trim()) next = next.nextElementSibling;
                             if(next) return next.innerText.trim();
                             
                             const row = el.closest('.row');
                             if(row && row.nextElementSibling) {
                                 return row.nextElementSibling.innerText.trim();
                             }
                        }
                        return null;
                    }""")
                    if contractor_text:
                        item.contractor = contractor_text
                    
                    item.status = "Awarded"

            except Exception as e:
                logger.warning(f"       Failed to parse Award tab: {e}")

            return item
            
        except Exception as e:
            logger.error(f"Failed to parse detail page: {e}")
            return None




