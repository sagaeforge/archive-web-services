import scrapy
from src.items import ProjectItem

class PubSpider(scrapy.Spider):
    name = "pub"
    allowed_domains = ["pub.gov.sg"]
    start_urls = ["https://www.pub.gov.sg/"]

    async def parse(self, response):
        # PUB lists upcoming tenders in a table (Future projects)
        # Active tenders are on GeBIZ.
        
        # Selector for the table rows
        rows = response.css('table.table.table-striped tbody tr')
        
        for row in rows:
            cols = row.css('td')
            if len(cols) < 3:
                continue
                
            item = ProjectItem()
            item['country'] = 'SG'
            item['source'] = 'PUB'
            item['client'] = 'PUB, Singapore\'s National Water Agency'
            
            # Column 2: Date (e.g., "Jan 2026")
            date_text = cols[1].css('::text').get('').strip()
            item['published_date'] = date_text # Actually expected date
            
            # Column 3: Title
            item['title'] = cols[2].css('::text').get('').strip()
            
            # Column 6: Contact / Extra Info
            contact = cols[5].css('::text').get('').strip()
            
            # Column 7: Department
            dept = cols[6].css('::text').get('').strip()
            
            item['extra_data'] = {
                'expected_date': date_text,
                'department': dept,
                'contact': contact,
                'is_upcoming': True
            }
            
            item['status'] = 'Upcoming'
            item['source_url'] = response.url
            
            yield item
