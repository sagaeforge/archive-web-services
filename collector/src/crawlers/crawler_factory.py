"""
Crawler Factory

Factory pattern for creating crawler instances.
"""

from typing import Optional
from src.crawlers.base_crawler import BaseCrawler
from src.crawlers.singapore.gebiz_playwright import GeBIZCrawler
from src.crawlers.singapore.bca_playwright import BCACrawler
from src.config import CRAWLER_CONFIG


class CrawlerFactory:
    """Factory for creating crawler instances."""
    
    # Registry of available crawlers
    _crawlers = {
        'gebiz': GeBIZCrawler,
        'bca': BCACrawler,
    }
    
    @classmethod
    def create(
        cls,
        source: str,
        headless: Optional[bool] = None,
        limit: Optional[int] = None,
        dry_run: bool = False
    ) -> BaseCrawler:
        """
        Create a crawler instance for the specified source.
        
        Args:
            source: Source name ('gebiz', 'bca', etc.)
            headless: Run browser in headless mode (None = use default)
            limit: Limit number of items to process
            dry_run: Skip storage operations
            
        Returns:
            Crawler instance
            
        Raises:
            ValueError: If source is not supported
        """
        source_lower = source.lower()
        
        if source_lower not in cls._crawlers:
            available = ', '.join(cls._crawlers.keys())
            raise ValueError(
                f"Unknown source '{source}'. Available sources: {available}"
            )
        
        # Get source configuration
        config = CRAWLER_CONFIG.get(source_lower, {})
        
        # Use provided values or fall back to config defaults
        if headless is None:
            headless = config.get('default_headless', True)
        
        if limit is None:
            limit = config.get('default_limit', None)
        
        max_concurrent_pages = config.get('max_concurrent_pages', 1)
        
        # Create crawler instance
        crawler_class = cls._crawlers[source_lower]
        return crawler_class(
            headless=headless,
            limit=limit,
            dry_run=dry_run,
            max_concurrent_pages=max_concurrent_pages
        )
    
    @classmethod
    def list_sources(cls) -> list:
        """
        Get list of available sources.
        
        Returns:
            List of source names
        """
        return list(cls._crawlers.keys())
    
    @classmethod
    def register(cls, source: str, crawler_class: type):
        """
        Register a new crawler.
        
        Args:
            source: Source name
            crawler_class: Crawler class (must inherit from BaseCrawler)
        """
        if not issubclass(crawler_class, BaseCrawler):
            raise TypeError(
                f"{crawler_class} must inherit from BaseCrawler"
            )
        
        cls._crawlers[source.lower()] = crawler_class
