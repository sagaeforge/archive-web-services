import scrapy
from src.items import ProjectItem
from scrapy_playwright.page import PageMethod

class GebizSpider(scrapy.Spider):
    name = "gebiz"
    allowed_domains = ["gebiz.gov.sg"]
    start_urls = ["https://www.gebiz.gov.sg/"]

    def start_requests(self):
        # GeBIZ often requires specific navigation or POST requests to search
        # This is a placeholder for the actual navigation logic
        yield scrapy.Request(
            url=self.start_urls[0],
            callback=self.parse,
            meta=dict(
                playwright=True,
                playwright_include_page=True, 
                playwright_page_methods=[
                    PageMethod("wait_for_selector", "body"),
                ]
            )
        )

    async def parse(self, response):
        page = response.meta["playwright_page"]
        
        # GeBIZ sometimes loads results dynamically. 
        # Wait for the main list container
        try:
            await page.wait_for_selector(".formRepeat_MAIN")
        except:
            self.logger.error("Timeout waiting for tender list")
            await page.close()
            return

        # Extract items using Playwright or return HTML to Scrapy
        # Here we'll use page.content() and let Scrapy's selector handle it for consistency
        content = await page.content()
        sel = scrapy.Selector(text=content)
        
        # Identify tender rows
        tenders = sel.css('.formRepeat_MAIN > .row')
        
        for tender in tenders:
            item = ProjectItem()
            item['country'] = 'SG'
            item['source'] = 'GeBIZ'
            
            # Title & Link
            title_el = tender.css('.commandLink_TITLE-BLUE')
            item['title'] = title_el.css('::text').get('').strip()
            relative_link = title_el.css('::attr(href)').get()
            if relative_link:
                item['source_url'] = response.urljoin(relative_link)
            
            # Text based extraction for Ref No, Dates
            # The structure is nested, so we extract all text and parse
            full_text = " ".join(tender.css('::text').getall())
            
            # Ref No (Simple regex approach based on observation)
            import re
            # Pattern: "Tender - Ref No" or "Request for Information - Ref No"
            # Looking for the bold text usually in the header part
            # For now, we try to find the Ref No pattern if visible
            # Ref No often appears after "Quotation" or "Tender"
            
            # Ref No extraction logic can be refined. 
            # In the DOM analysis, it was in the header of the container or nearby.
            # Let's try to find it from specific text nodes if possible, but regex on full text is robust for now.
            ref_match = re.search(r'(Tender|Quotation|RFI|PT)\s+-\s+([A-Za-z0-9\-/]+)', full_text)
            if ref_match:
                item['project_id'] = ref_match.group(2)
            
            # Published Date
            # Found near "Published" label
            pub_match = re.search(r'Published\s*(\d{2}\s+[A-Za-z]+\s+\d{4})', full_text)
            if pub_match:
                item['published_date'] = pub_match.group(1)
                
            # Closing Date
            # Found near "Closing on"
            close_match = re.search(r'Closing on\s*(\d{2}\s+[A-Za-z]+\s+\d{4})', full_text)
            if close_match:
                item['closing_date'] = close_match.group(1)
            
            item['status'] = 'Open' # Assumed if listed here
            
            yield item
            
        await page.close()
