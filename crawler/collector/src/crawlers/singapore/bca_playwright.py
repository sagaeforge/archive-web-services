"""
BCA Playwright Crawler

Scrapes awarded project data from BCA PDFs and website.
"""

import logging
import re
import io
from typing import List, Optional
from playwright.async_api import Browser, Page
import pdfplumber

from src.crawlers.base_crawler import BaseCrawler
from src.items import ProjectItem

logger = logging.getLogger(__name__)


class BCACrawler(BaseCrawler):
    """BCA-specific crawler implementation."""
    
    # BCA-specific URLs
    BCA_PUBLICATIONS_URL = "https://www1.bca.gov.sg/e-services/key-construction-information"
    BCA_DIRECTORY_URL = "https://www1.bca.gov.sg/bca-directory"
    BCA_PDF_DIRECT_URL = "https://www1.bca.gov.sg/docs/default-source/docs-corp-form/free_pjt_list.pdf"
    
    def __init__(
        self,
        headless: bool = True,
        limit: Optional[int] = None,
        dry_run: bool = False,
        max_concurrent_pages: int = 5
    ):
        """
        Initialize BCA crawler.
        
        Args:
            headless: Run browser in headless mode
            limit: Limit number of items to process
            dry_run: Skip storage operations
            max_concurrent_pages: Maximum concurrent pages (BCA allows more)
        """
        super().__init__(
            source='BCA',
            headless=headless,
            limit=limit,
            dry_run=dry_run,
            max_concurrent_pages=max_concurrent_pages
        )
    
    async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
        """
        Scrape BCA data from PDFs and website.
        
        Args:
            browser: Playwright browser instance
            
        Returns:
            List of ProjectItem objects
        """
        # Step 1: Scrape awarded projects from PDFs
        logger.info(f"📄 Scraping awarded projects from BCA PDFs")
        bca_projects = await self.scrape_awarded_projects_pdf(browser)
        logger.info(f"   Found {len(bca_projects)} awarded projects from BCA")
        
        # Step 2: Scrape BCA website for additional tender summaries
        logger.info(f"🌐 Scraping BCA website for tender summaries")
        page = await browser.new_page()
        try:
            bca_summaries = await self.scrape_bca_summaries(page)
            logger.info(f"   Found {len(bca_summaries)} tender summaries from BCA website")
        finally:
            await page.close()
        
        # Combine all data
        all_bca_data = bca_projects + bca_summaries
        return all_bca_data
    
    async def scrape_awarded_projects_pdf(self, browser: Browser) -> List[ProjectItem]:
        """
        Scrape awarded projects from BCA PDF reports.
        
        Args:
            browser: Playwright browser instance
            
        Returns:
            List of ProjectItem objects
        """
        projects = []
        page = await browser.new_page()
        
        try:
            # Try direct PDF download first
            pdf_url = self.BCA_PDF_DIRECT_URL
            logger.info(f"   Downloading PDF directly from: {pdf_url}")
            
            try:
                response = await page.request.get(pdf_url)
                pdf_bytes = await response.body()
                
                # Parse PDF
                logger.info(f"   Parsing PDF...")
                projects = self.parse_awarded_projects_pdf(pdf_bytes)
                logger.info(f"   Extracted {len(projects)} projects from PDF")
                
            except Exception as e:
                logger.warning(f"   Direct PDF download failed: {e}")
                logger.info(f"   Trying to find PDF link on publications page...")
                
                # Fallback: Navigate to publications page and find PDF link
                await page.goto(self.BCA_PUBLICATIONS_URL)
                await page.wait_for_load_state("networkidle")
                
                # Look for PDF links with improved selectors
                pdf_links = await page.evaluate("""() => {
                    const links = Array.from(document.querySelectorAll('a'));
                    return links
                        .filter(a => {
                            const text = a.textContent.toLowerCase();
                            const href = a.href.toLowerCase();
                            return (text.includes('project') && text.includes('awarded')) ||
                                   text.includes('16m') ||
                                   href.includes('free_pjt_list.pdf');
                        })
                        .map(a => ({
                            text: a.textContent.trim(),
                            href: a.href
                        }));
                }""")
                
                logger.info(f"   Found {len(pdf_links)} PDF links")
                
                if pdf_links:
                    pdf_url = pdf_links[0]['href']
                    logger.info(f"   Downloading PDF from: {pdf_url}")
                    
                    # Download PDF
                    response = await page.request.get(pdf_url)
                    pdf_bytes = await response.body()
                    
                    # Parse PDF
                    logger.info(f"   Parsing PDF...")
                    projects = self.parse_awarded_projects_pdf(pdf_bytes)
                    logger.info(f"   Extracted {len(projects)} projects from PDF")
                
        except Exception as e:
            logger.error(f"Failed to scrape awarded projects PDF: {e}")
        
        finally:
            await page.close()
        
        return projects
    
    def parse_awarded_projects_pdf(self, pdf_bytes: bytes) -> List[ProjectItem]:
        """
        Parse BCA awarded projects PDF.
        
        Args:
            pdf_bytes: PDF file content
            
        Returns:
            List of ProjectItem objects
        """
        projects = []
        
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Extract tables from the page
                    tables = page.extract_tables()
                    
                    for table in tables:
                        if not table or len(table) < 2:
                            continue
                        
                        # Assume first row is header
                        headers = [str(h).strip().lower() if h else '' for h in table[0]]
                        
                        # Find column indices
                        desc_idx = next((i for i, h in enumerate(headers) if 'description' in h or 'project' in h), None)
                        type_idx = next((i for i, h in enumerate(headers) if 'type' in h or 'development' in h), None)
                        consultant_idx = next((i for i, h in enumerate(headers) if 'consultant' in h), None)
                        contractor_idx = next((i for i, h in enumerate(headers) if 'contractor' in h), None)
                        cost_idx = next((i for i, h in enumerate(headers) if 'cost' in h or 'value' in h), None)
                        date_idx = next((i for i, h in enumerate(headers) if 'date' in h or 'award' in h), None)
                        
                        # Process data rows
                        for row in table[1:]:
                            if not row or len(row) < 2:
                                continue
                            
                            # Skip empty rows
                            if all(not cell or str(cell).strip() == '' for cell in row):
                                continue
                            
                            # Create ProjectItem
                            project = ProjectItem(
                                source='BCA',
                                country='SG',
                                status='Awarded',
                                data_source='bca-pdf'
                            )
                            
                            # Extract data
                            if desc_idx is not None and desc_idx < len(row):
                                project.title = str(row[desc_idx]).strip()
                                project.description = project.title
                            
                            if type_idx is not None and type_idx < len(row):
                                project.category = str(row[type_idx]).strip()
                            
                            if consultant_idx is not None and consultant_idx < len(row):
                                project.consultant = str(row[consultant_idx]).strip()
                            
                            if contractor_idx is not None and contractor_idx < len(row):
                                project.contractor = str(row[contractor_idx]).strip()
                            
                            if cost_idx is not None and cost_idx < len(row):
                                project.awarded_amount = str(row[cost_idx]).strip()
                                project.value = project.awarded_amount
                            
                            if date_idx is not None and date_idx < len(row):
                                date_str = str(row[date_idx]).strip()
                                project.award_date = self.parse_date(date_str)
                            
                            # Set agency
                            project.agency = "Building and Construction Authority"
                            project.client = "Building and Construction Authority"
                            
                            # Set tender detail
                            project.tender_detail.opportunity_status = 'Closed'
                            
                            # Only add if we have meaningful data
                            if project.title and project.title.strip():
                                projects.append(project)
                
        except Exception as e:
            logger.error(f"Failed to parse PDF: {e}")
        
        return projects
    
    async def scrape_bca_summaries(self, page: Page) -> List[ProjectItem]:
        """
        Scrape BCA website for tender summaries.
        
        Args:
            page: Playwright page
            
        Returns:
            List of ProjectItem objects
        """
        summaries = []
        
        try:
            # Navigate to BCA procurement page
            logger.info(f"   Navigating to BCA procurement page...")
            await page.goto("https://www.bca.gov.sg/procurement/tender-stage")
            await page.wait_for_load_state("networkidle")
            
            # Look for tender information
            tender_elements = await page.query_selector_all('.tender-item, .project-item, article, .card')
            
            logger.info(f"   Found {len(tender_elements)} potential tender elements")
            
            for element in tender_elements[:self.limit] if self.limit else tender_elements:
                try:
                    # Extract text content
                    text_content = await element.text_content()
                    
                    if not text_content or len(text_content.strip()) < 20:
                        continue
                    
                    # Create ProjectItem
                    project = ProjectItem(
                        source='BCA',
                        country='SG',
                        data_source='bca-web'
                    )
                    
                    # Try to extract tender ID using regex
                    tender_id_match = re.search(r'\b([A-Z]{2,4}\d+[A-Z0-9\-/]+)\b', text_content)
                    if tender_id_match:
                        project.tender_id = tender_id_match.group(1)
                        project.external_reference_id = project.tender_id
                    
                    # Extract title (first line or heading)
                    heading = await element.query_selector('h1, h2, h3, h4, .title, .heading')
                    if heading:
                        project.title = (await heading.text_content()).strip()
                    else:
                        # Use first 100 chars as title
                        project.title = text_content.strip()[:100]
                    
                    # Set description
                    project.description = text_content.strip()[:500]
                    
                    # Set agency
                    project.agency = "Building and Construction Authority"
                    project.client = "Building and Construction Authority"
                    
                    # Try to extract link
                    link = await element.query_selector('a')
                    if link:
                        href = await link.get_attribute('href')
                        if href:
                            if href.startswith('/'):
                                project.source_url = f"https://www.bca.gov.sg{href}"
                            else:
                                project.source_url = href
                    
                    summaries.append(project)
                    
                except Exception as e:
                    logger.warning(f"Failed to parse tender element: {e}")
                    continue
            
        except Exception as e:
            logger.warning(f"Failed to scrape BCA summaries: {e}")
        
        return summaries
    
    def match_with_gebiz(self, bca_data: List[ProjectItem], gebiz_data: List[ProjectItem]) -> List[ProjectItem]:
        """
        Match BCA data with GeBIZ data and enrich.
        
        Args:
            bca_data: List of BCA projects
            gebiz_data: List of GeBIZ projects
            
        Returns:
            List of enriched ProjectItem objects
        """
        matched = []
        gebiz_lookup = {p.tender_id: p for p in gebiz_data if p.tender_id}
        
        for bca_item in bca_data:
            # Try to find matching GeBIZ item
            gebiz_item = None
            
            if bca_item.tender_id:
                gebiz_item = gebiz_lookup.get(bca_item.tender_id)
            
            if gebiz_item:
                # Enrich GeBIZ item with BCA data
                if bca_item.contractor and not gebiz_item.contractor:
                    gebiz_item.contractor = bca_item.contractor
                
                if bca_item.consultant and not gebiz_item.consultant:
                    gebiz_item.consultant = bca_item.consultant
                
                if bca_item.awarded_amount and not gebiz_item.awarded_amount:
                    gebiz_item.awarded_amount = bca_item.awarded_amount
                
                if bca_item.award_date and not gebiz_item.award_date:
                    gebiz_item.award_date = bca_item.award_date
                
                gebiz_item.data_source = 'bca+gebiz'
                matched.append(gebiz_item)
            else:
                # No match, use BCA data as-is
                matched.append(bca_item)
        
        return matched
