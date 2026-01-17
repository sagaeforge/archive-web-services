import scrapy
from src.items import ProjectItem

class BcaSpider(scrapy.Spider):
    name = "bca"
    allowed_domains = ["bca.gov.sg"]
    start_urls = ["https://www1.bca.gov.sg/procurement"]

    def parse(self, response):
        # BCA redirects most active tenders to GeBIZ.
        # Upcoming projections are behind login (InfoNet) or in PDF reports.
        # This spider currently serves as a placeholder or to scrape specific published reports if added to start_urls.
        
        self.logger.info("BCA procurement page visited. Most data is on GeBIZ.")
        
        # Example: Scrape static links to PDF reports if available
        for link in response.css('a'):
            href = link.attrib.get('href')
            text = link.css('::text').get('').strip()
            
            if "Awarded Projects" in text and href.endswith('.pdf'):
                 item = ProjectItem()
                 item['source'] = 'BCA'
                 item['country'] = 'SG'
                 item['title'] = text
                 item['documents'] = [response.urljoin(href)]
                 item['status'] = 'Awarded List'
                 yield item
