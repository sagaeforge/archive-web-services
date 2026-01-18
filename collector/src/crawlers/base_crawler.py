"""
Base Crawler Class

Provides common functionality for all crawlers including:
- Browser management
- Storage integration
- Logging and statistics
- Dry-run mode support
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import List, Optional
from playwright.async_api import async_playwright, Browser, Page
from datetime import datetime

from src.api.storage import StorageClient
from src.items import ProjectItem
import sys

# Configure logging for immediate output
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    force=True,
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
# Force unbuffered output
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(line_buffering=True)
    
logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    """Abstract base class for all crawlers."""
    
    def __init__(
        self,
        source: str,
        headless: bool = False,
        limit: Optional[int] = None,
        dry_run: bool = False,
        max_concurrent_pages: int = 1
    ):
        """
        Initialize base crawler.
        
        Args:
            source: Data source name (e.g., 'GeBIZ', 'BCA')
            headless: Run browser in headless mode
            limit: Limit number of items to process
            dry_run: Skip storage operations (for testing)
            max_concurrent_pages: Maximum number of concurrent browser pages
        """
        self.source = source
        self.headless = headless
        self.limit = limit
        self.dry_run = dry_run
        self.max_concurrent_pages = max_concurrent_pages
        
        # Initialize storage client (unless dry-run)
        self.storage_client = StorageClient() if not dry_run else None
        
        # Statistics
        self.scraped_count = 0
        self.skipped_count = 0
        self.start_time = None
        self.end_time = None
    
    @abstractmethod
    async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
        """
        Scrape data from the source.
        
        This method must be implemented by each crawler.
        
        Args:
            browser: Playwright browser instance
            
        Returns:
            List of ProjectItem objects
        """
        pass
    
    async def run(self):
        """Main execution method."""
        self.start_time = datetime.utcnow()
        logger.info(f"🚀 Starting {self.source} Crawler")
        logger.info(f"   Headless: {self.headless}")
        logger.info(f"   Limit: {self.limit or 'None'}")
        logger.info(f"   Dry Run: {self.dry_run}")
        logger.info(f"   Max Concurrent Pages: {self.max_concurrent_pages}")
        logger.info("")
        
        projects = []
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=self.headless)
                logger.info(f"🌐 Browser launched (headless={self.headless})")
                
                try:
                    # Call source-specific scraping logic
                    projects = await self.scrape_data(browser)
                    logger.info(f"📊 Total data collected: {len(projects)} items")
                    
                finally:
                    await browser.close()
                    logger.info("🌐 Browser closed")
            
            # Save projects to storage
            if projects:
                await self.save_projects(projects)
            
        except Exception as e:
            logger.error(f"❌ Crawler failed: {e}", exc_info=True)
            raise
        
        finally:
            self.end_time = datetime.utcnow()
            self.print_summary(projects)
    
    async def save_projects(self, projects: List[ProjectItem]):
        """
        Save projects to storage.
        
        Args:
            projects: List of ProjectItem objects to save
        """
        logger.info(f"💾 Saving {len(projects)} projects to storage...")
        
        # Apply limit if specified
        projects_to_save = projects[:self.limit] if self.limit else projects
        
        for project in projects_to_save:
            import json
            logger.info(f"   --------------------------------------------------")
            logger.info(f"   📦 Project: {project.tender_id or project.title}")
            logger.info(f"      Title: {project.title}")
            logger.info(f"      Category: {project.category}")
            logger.info(f"      Contractor: {project.contractor}")
            logger.info(f"      Awarded Amount: {project.awarded_amount}")
            
            if self.dry_run:
                logger.info(f"      🔍 DRY RUN - Skipping storage save")
                self.scraped_count += 1
            else:
                try:
                    success = await self.storage_client.create_project(
                        project.model_dump(mode='json')
                    )
                    if success:
                        self.scraped_count += 1
                        logger.info(f"      ✅ Status: SUCCESS")
                    else:
                        self.skipped_count += 1
                        logger.warning(f"      ❌ Status: FAILED")
                except Exception as e:
                    self.skipped_count += 1
                    logger.error(f"      ❌ Status: ERROR - {e}")
            
            logger.info(f"   --------------------------------------------------")
    
    def print_summary(self, projects: Optional[List[ProjectItem]] = None):
        """
        Print crawling session summary.
        
        Args:
            projects: List of all collected projects (optional for override)
        """
        duration = (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else 0
        
        logger.info(f"🎉 Crawling Session Complete!")
        logger.info(f"   📊 Statistics:")
        logger.info(f"      - Source: {self.source}")
        logger.info(f"      - Total Collected: {len(projects) if projects else 0}")
        logger.info(f"      - Successfully Saved: {self.scraped_count}")
        logger.info(f"      - Skipped/Failed: {self.skipped_count}")
        logger.info(f"      - Duration: {duration:.2f} seconds")
        
        if self.dry_run:
            logger.info(f"      - Mode: DRY RUN (no data saved)")
    
    def parse_date(self, date_str: str) -> Optional[str]:
        """
        Parse date string to ISO format.
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            ISO format date string or original string
        """
        if not date_str:
            return None
        
        # Common date formats
        date_formats = [
            "%d %b %Y",      # 01 Dec 2025
            "%d/%m/%Y",      # 01/12/2025
            "%Y-%m-%d",      # 2025-12-01
            "%b %Y",         # Dec 2025
            "%B %Y",         # December 2025
        ]
        
        for fmt in date_formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.isoformat()
            except ValueError:
                continue
        
        # Return original if can't parse
        return date_str
