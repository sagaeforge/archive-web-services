import scrapy
from src.items import ProjectItem
from scrapy_playwright.page import PageMethod
import re
import asyncio

class GebizSpider(scrapy.Spider):
    name = "gebiz"
    # start_urls = ["https://www.gebiz.gov.sg/"] 
    
    # Construction-related category keywords for filtering
    CONSTRUCTION_CATEGORIES = [
        'Construction',  # Catches "Construction", "Construction Services", "Construction ⇒ Others", etc.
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
    
    custom_settings = {
        "PLAYWRIGHT_LAUNCH_OPTIONS": {
            "headless": False,
            "timeout": 60000, 
        },
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "LOG_LEVEL": "INFO"
    }

    def start_requests(self):
        yield scrapy.Request(
            url="https://www.gebiz.gov.sg/",
            meta={
                "playwright": True,
                "playwright_include_page": True,
                "playwright_context": "default",
            },
            callback=self.parse
        )

    async def parse(self, response):
        """
        Main parsing loop with SEARCH.
        1. Access Page.
        2. Perform Search for "construction".
        3. Parse Open opportunities (SearchResults).
        4. Switch to "Closed" tab.
        5. Parse Closed opportunities.
        """
        page = response.meta["playwright_page"]
        
        # --- 1. SEARCH EXECUTION ---
        # Based on browser subagent analysis: GeBIZ uses JavaServer Faces with 500ms debounce
        self.logger.info("Performing Search for 'construction'...")
        try:
            # Use CLASS selectors (IDs are dynamic in JSF)
            search_input_selector = 'input.subBannerSearchBarAdvanced_INPUT-TEXT'
            go_button_selector = 'input.subBannerSearchBar_BUTTON-GO'
            
            # Wait for search input
            await page.wait_for_selector(search_input_selector, timeout=15000)
            
            # Focus and type with delay (triggers keyup events for JS debounce)
            await page.focus(search_input_selector)
            await page.type(search_input_selector, 'construction', delay=100)
            
            # Wait for GeBIZ's 500ms debounce + buffer
            await page.wait_for_timeout(1000)
            
            # Click Go button
            await page.click(go_button_selector)
            
            # Wait for navigation/results
            await page.wait_for_load_state('networkidle', timeout=15000)
            
            # Wait for results to appear
            await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=15000)
            
            # Count items and log success
            item_count = len(await page.query_selector_all('a.commandLink_TITLE-BLUE'))
            self.logger.info(f"✅ Search successful! Found {item_count} items on first page of OPEN tenders")
            
        except Exception as e:
            self.logger.error(f"Search failed: {e}")
            return

        # --- 2. PROCESS OPEN TENDERS ---
        self.logger.info("Processing OPEN search results...")
        try:
            async for item in self.process_all_pages(page):
                yield item
        except Exception as e:
            self.logger.error(f"Error processing OPEN tenders: {e}")
        
        # --- 3. SWITCH TO CLOSED/AWARDED ---
        self.logger.info("Switching to CLOSED search results...")
        try:
            # Click "Closed" Tab
            await page.wait_for_load_state("networkidle")
            
            closed_tab = await page.query_selector("input[value*='Closed']")
            if not closed_tab:
                 closed_tab = await page.query_selector("//input[contains(@value, 'Closed')]")

            if closed_tab:
                # Use JS click for reliability with JSF
                await page.evaluate("element => element.click()", closed_tab)
                await page.wait_for_timeout(5000) # Wait for load of Closed list
            else:
                self.logger.error("Could not find 'Closed' tab")
                return
            
            # Process Closed Tenders
            self.logger.info("Processing CLOSED/AWARDED tenders...")
            async for item in self.process_all_pages(page):
                yield item
            
        except Exception as e:
            self.logger.error(f"Failed to switch/process Closed tab: {e}")
            await page.screenshot(path="gebiz_closed_error.png", full_page=True)

    async def process_all_pages(self, page):
        """
        Iterates through pagination and processes each list page.
        """
        page_num = 1
        while True:
            self.logger.info(f"Processing Page {page_num}")
            
            # Scroll to bottom to ensure all items/pagination are loaded
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
            
            # Wait for list
            try:
                await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=10000)
            except:
                self.logger.info("No items on this page.")
                break
                
            count = len(await page.query_selector_all('a.commandLink_TITLE-BLUE'))
            self.logger.info(f"Found {count} items.")
            
            if count == 0:
                break

            for i in range(count):
                # Re-query
                links = await page.query_selector_all('a.commandLink_TITLE-BLUE')
                if i >= len(links): break
                
                link = links[i]
                
                # Navigate: OPEN IN NEW TAB STRATEGY
                try:
                    # Scroll 
                    await link.scroll_into_view_if_needed()
                    
                    # Extract Title from List
                    list_title = await link.inner_text()
                    list_title = list_title.strip()
                    self.logger.info(f"Processing Item: {list_title[:50]}...")
                    
                    # 1. Force target="_blank"
                    await page.evaluate("element => element.setAttribute('target', '_blank')", link)
                    
                    # 2. Click and wait for new page
                    async with page.context.expect_page() as new_page_info:
                        await link.click()
                    
                    new_page = await new_page_info.value
                    await new_page.wait_for_load_state("domcontentloaded")
                    
                    # 3. Scrape New Page
                    try:
                        # Wait for Title or Content
                        await new_page.wait_for_selector('.formSectionHeader2_MAIN, .commandButton_BACK-BLUE-TEXT', timeout=20000)
                        item = await self.parse_detail_content(new_page, list_title)
                        if item:
                            yield item
                    except Exception as e:
                        self.logger.error(f"Error scraping detail on new page: {e}")
                    
                    # 4. Close New Page
                    await new_page.close()
                    
                except Exception as e:
                    self.logger.warning(f"Navigation/New Page failed for item {i}: {e}")
                    # Ensure List is still alive
                    try:
                         # Bring main page to front? or check selector
                         await page.wait_for_selector('a.commandLink_TITLE-BLUE', timeout=5000)
                    except:
                         self.logger.error("List page lost! Attempting reload.")
                         await page.reload()
                    continue
                
                # Back logic removed (Using New Tab Strategy)

            # --- PAGINATION NEXT ---
            # Scroll to bottom to find Next button
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(1000)
            
            # Selectors for Next Button
            # 1. input[id$='_Next_2'] (Specific)
            # 2. input[value='Next'] (Generic)
            # 3. a:has-text("Next") (Link)
            
            next_btn = await page.query_selector("input[id$='_Next_2']")
            if not next_btn:
                 next_btn = await page.query_selector("input[value='Next']")
            if not next_btn:
                 next_btn = await page.query_selector("a:has-text('Next')")
            
            if next_btn:
                self.logger.info(f"Found Next button: {next_btn}")
                try:
                    await next_btn.click()
                    await page.wait_for_timeout(5000) # Wait for page load
                    page_num += 1
                except Exception as e:
                     self.logger.error(f"Pagination click failed: {e}")
                     break
            else:
                self.logger.info("No Next button found. End of list.")
                break

    async def parse_detail_content(self, page, list_title=None):
        item = ProjectItem()
        item['source'] = 'GeBIZ'
        item['country'] = 'SG'
        
        content = await page.content()
        sel = scrapy.Selector(text=content)
        
        # --- ROBUST SELECTORS ---
        
        if list_title:
             title = list_title
        else:
             # Fallback to Detail Page extraction (usually worse)
             title = sel.css('.formSectionHeader1_MAIN').xpath('string(.)').get()
             if not title:
                candidates = sel.css('.formSectionHeader2_MAIN').xpath('string(.)').getall()
                for c in candidates:
                    if "CONTACT PERSON" not in c.upper() and "WHO TO CONTACT" not in c.upper():
                        title = c
                        break
        
        # Strategy 3: Previous fallback
        if not title:
             title = sel.css('.commandButton_BACK-BLUE-TEXT + div').xpath('string(.)').get()
        
        if not title:
             await page.screenshot(path=f"gebiz_unknown_title_{int(page.id if hasattr(page,'id') else 0)}.png", full_page=True)
             
        item['title'] = title.strip() if title else "Unknown Title"

        # Client / Agency
        agency = sel.xpath("//label[contains(., 'Agency')]/ancestor::div[contains(@class, 'row')][1]/div[last()]//text()").get()
        if agency:
            agency = agency.strip()
            # Validation: Reject List Page Scrapes (before setting)
            if agency == 'Title' or item['title'] == 'Title':
                self.logger.warning(f"Rejecting invalid item (List Page detected): {item['title']}")
                return None
            item['client'] = agency

        # Description
        # Try specific description class first
        desc = sel.css('.outputText_DESCRIPTION-GRAY').xpath('string(.)').get()
        if not desc:
             desc = sel.css('.commandButton_BACK-BLUE-TEXT + div').xpath('string(.)').get()
        if desc: item['description'] = desc.strip()
        else: item['description'] = item['title']

        # Published Date
        # Selector: Label "Published" -> Following Value
        pub_date = sel.xpath("//label[contains(., 'Published')]/following::div[contains(@class, 'formOutputText_VALUE-DIV')][1]//text()").get()
        if pub_date:
            item['published_date'] = pub_date.strip()
        
        # Closing Date
        # Selector: Find the shaded_BLUE container with "Closing on" label,
        # then get the following sibling shaded_BLUE container's outputText_NAME-BLACK div
        # The date and time are in the same div, separated by a <br> tag
        closing_parts = sel.xpath(
            "//div[contains(@class, 'shaded_BLUE') and .//div[contains(text(), 'Closing on')]]"
            "/following-sibling::div[contains(@class, 'shaded_BLUE')]"
            "//div[contains(@class, 'outputText_NAME-BLACK')]//text()"
        ).getall()
        
        if closing_parts:
            # Join date and time parts (e.g., "27 Feb 2026" and "04:00PM")
            item['closing_date'] = ' '.join([part.strip() for part in closing_parts if part.strip()])

        # Category
        category = sel.xpath("//label[contains(., 'Procurement Category')]/ancestor::div[contains(@class, 'row')][1]/div[last()]//text()").get()
        category = category.strip() if category else "Unknown"
        
        # Validation 1: Reject if category is "Title" (list page scrape)
        if category == "Title":
            self.logger.warning(f"Rejecting item with 'Title' category (list page scrape): {item['title'][:40]}")
            return None
        
        # Validation 2: Filter non-construction categories
        is_construction = any(keyword.lower() in category.lower() for keyword in self.CONSTRUCTION_CATEGORIES)
        if not is_construction:
            self.logger.info(f"Skipping non-construction project: {item['title'][:40]} (Category: {category})")
            return None
        
        item['extra_data'] = {'category': category}
        
        # ID Extraction
        url = page.url
        match = re.search(r'docCode=([A-Z0-9]+)', url)
        if match:
            item['project_id'] = match.group(1)
        else:
            # Fallback
            safe_title = re.sub(r'\W+', '_', item['title'])[:20]
            item['project_id'] = safe_title
            # Add random suffix if needed to avoid dupes?
            import random
            item['project_id'] += f"_{random.randint(100,999)}"
            
        item['source_url'] = url
        
        self.logger.info(f"Parsed: {item['project_id']} - {item['title'][:30]}")
        
        # Documents
        doc_candidates = sel.css('.commandLink_SUB-LABEL-NO-SPACE::text, span::text').getall()
        clean_docs = [d.strip() for d in doc_candidates if d.strip().lower().endswith('.pdf')]
        item['documents'] = list(set(clean_docs))
        
        return item
