import scrapy
from src.items import ProjectItem

class LtaSpider(scrapy.Spider):
    name = "lta"
    allowed_domains = ["lta.gov.sg"]
    start_urls = ["https://www.lta.gov.sg/content/ltagov/en/industry_innovations/industry_matters/tenders_contracts.html"]

    def parse(self, response):
        # LTA Tender page structure: .p-5.border containers
        # We look for blocks that have "Contract Ref." to ensure it's a tender block
        
        import re
        
        for block in response.css('.p-5.border'):
            # Check if this block is a tender by looking for specific labels
            text_content = block.get()
            if "Contract Ref." not in text_content:
                continue
                
            item = ProjectItem()
            item['country'] = 'SG'
            item['source'] = 'LTA'
            item['client'] = 'Land Transport Authority'
            
            # Title
            item['title'] = block.css('h5.description::text').get('').strip()
            
            # Contract Ref (Project ID)
            # Structure: <p><strong>Contract Ref.</strong> ... text ... </p>
            # We can iterate through p tags to find the one with the label
            for p in block.css('p'):
                if "Contract Ref." in p.get():
                    # Extract text after the strong tag or label
                    full_p_text = "".join(p.css('::text').getall())
                    item['project_id'] = full_p_text.replace('Contract Ref.', '').strip()
                    break
            
            # Dates
            # Found in div.tender-attr.row > div > label "Published Date:" / "Closing Date/Time:"
            # The value is in the text node following the label
            
            for row in block.css('div.tender-attr'):
                row_text = "".join(row.css('::text').getall())
                if "Published Date:" in row_text:
                    pub_match = re.search(r'Published Date:\s*(\d{2}\s+[A-Za-z]{3}\s+\d{4})', row_text)
                    if pub_match:
                        item['published_date'] = pub_match.group(1)
                        
                if "Closing Date/Time:" in row_text:
                    # Date might include time
                    close_match = re.search(r'Closing Date/Time:\s*(\d{2}\s+[A-Za-z]{3}\s+\d{4})', row_text)
                    if close_match:
                        item['closing_date'] = close_match.group(1)
            
            # Documents
            docs = []
            for link in block.css('a'):
                href = link.attrib.get('href')
                if href and (href.endswith('.pdf') or href.endswith('.zip')):
                    docs.append(response.urljoin(href))
            item['documents'] = docs
            item['source_url'] = response.url
            item['status'] = 'Open' # Default for this listing
            
            yield item
