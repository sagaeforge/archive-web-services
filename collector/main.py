#!/usr/bin/env python3
"""
Unified Crawler Entrypoint

Usage:
    python main.py gebiz [--limit N] [--headless/--no-headless] [--dry-run]
    python main.py bca [--limit N] [--headless/--no-headless] [--dry-run]
    python main.py all [--limit N] [--headless/--no-headless] [--dry-run]
    
Examples:
    python main.py gebiz --limit 50
    python main.py bca --dry-run
    python main.py all --limit 100 --no-headless
"""

import asyncio
import argparse
import sys
import os
import logging
from typing import List, Dict

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from crawlers.crawler_factory import CrawlerFactory

# Configure logging for immediate output
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    force=True,  # Force reconfiguration
    handlers=[
        logging.StreamHandler(sys.stdout)  # Explicit stdout handler
    ]
)
# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True)
logger = logging.getLogger(__name__)


class CrawlerRunner:
    """Unified crawler runner that executes multiple crawlers sequentially."""
    
    def __init__(self, sources: List[str], **kwargs):
        """
        Initialize crawler runner.
        
        Args:
            sources: List of source names to run
            **kwargs: Crawler configuration (limit, headless, dry_run)
        """
        self.sources = sources
        self.kwargs = kwargs
        self.results: Dict[str, bool] = {}
    
    async def run_single(self, source: str) -> bool:
        """
        Run a single crawler.
        
        Args:
            source: Source name
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"")
        logger.info(f"{'='*70}")
        logger.info(f"🚀 STARTING CRAWLER: {source.upper()}")
        logger.info(f"{'='*70}")
        logger.info(f"Configuration:")
        logger.info(f"  - Source: {source}")
        logger.info(f"  - Limit: {self.kwargs.get('limit', 'None')}")
        logger.info(f"  - Headless: {self.kwargs.get('headless', 'Default (False)')}")
        logger.info(f"  - Dry Run: {self.kwargs.get('dry_run', False)}")
        logger.info(f"{'='*70}")
        logger.info(f"")
        
        try:
            crawler = CrawlerFactory.create(source, **self.kwargs)
            await crawler.run()
            
            logger.info(f"")
            logger.info(f"{'='*70}")
            logger.info(f"✅ CRAWLER COMPLETED: {source.upper()}")
            logger.info(f"{'='*70}")
            logger.info(f"")
            
            return True
        except Exception as e:
            logger.error(f"")
            logger.error(f"{'='*70}")
            logger.error(f"❌ CRAWLER FAILED: {source.upper()}")
            logger.error(f"{'='*70}")
            logger.error(f"Error: {e}", exc_info=True)
            logger.error(f"")
            return False
    
    async def run(self):
        """Execute all crawlers in the queue."""
        total = len(self.sources)
        
        # Print header
        logger.info(f"")
        logger.info(f"{'='*70}")
        if total == 1:
            logger.info(f"🚀 RUNNING CRAWLER")
        else:
            logger.info(f"🚀 RUNNING {total} CRAWLERS")
        logger.info(f"{'='*70}")
        logger.info(f"Sources: {', '.join(self.sources)}")
        logger.info(f"Configuration:")
        logger.info(f"  - Limit: {self.kwargs.get('limit', 'None')}")
        logger.info(f"  - Headless: {self.kwargs.get('headless', 'Default (False)')}")
        logger.info(f"  - Dry Run: {self.kwargs.get('dry_run', False)}")
        logger.info(f"{'='*70}")
        logger.info(f"")
        
        # Run each crawler
        for i, source in enumerate(self.sources, 1):
            if total > 1:
                logger.info(f"")
                logger.info(f"{'─'*70}")
                logger.info(f"📍 Progress: {i}/{total} - Starting {source.upper()}")
                logger.info(f"{'─'*70}")
                logger.info(f"")
            
            success = await self.run_single(source)
            self.results[source] = success
            
            if not success and total > 1:
                logger.warning(f"⚠️  {source.upper()} failed, continuing with next crawler...")
        
        # Print summary if multiple crawlers
        if total > 1:
            self.print_summary()
    
    def print_summary(self):
        """Print summary of all crawler runs."""
        logger.info(f"")
        logger.info(f"{'='*70}")
        logger.info(f"📊 ALL CRAWLERS SUMMARY")
        logger.info(f"{'='*70}")
        
        success_count = sum(1 for s in self.results.values() if s)
        total_count = len(self.results)
        
        logger.info(f"Total: {total_count} crawlers")
        logger.info(f"Success: {success_count}")
        logger.info(f"Failed: {total_count - success_count}")
        logger.info(f"")
        logger.info(f"Results:")
        
        for source, success in self.results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            logger.info(f"  {source.upper()}: {status}")
        
        logger.info(f"{'='*70}")
        logger.info(f"")


def main():
    parser = argparse.ArgumentParser(
        description='Unified crawler entrypoint for Singapore construction data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run GeBIZ crawler with limit
  python main.py gebiz --limit 50

  # Run BCA crawler in dry-run mode (no storage)
  python main.py bca --dry-run

  # Run all crawlers with UI visible
  python main.py all --limit 100 --no-headless
  
  # Run with headless mode explicitly
  python main.py gebiz --headless --limit 10
        """
    )
    
    # Positional argument for source
    parser.add_argument(
        'source',
        choices=['gebiz', 'bca', 'all'],
        help='Data source to crawl (or "all" for all sources)'
    )
    
    # Optional arguments
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Limit number of items to scrape (default: no limit)'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        default=None,
        help='Run browser in headless mode (no UI)'
    )
    
    parser.add_argument(
        '--no-headless',
        dest='headless',
        action='store_false',
        help='Run browser with UI visible (default, useful for debugging)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=False,
        help='Skip storage operations - only collect and display data (for testing)'
    )
    
    args = parser.parse_args()
    
    # Prepare kwargs for crawler
    kwargs = {
        'limit': args.limit,
        'dry_run': args.dry_run,
    }
    
    # Only set headless if explicitly specified
    if args.headless is not None:
        kwargs['headless'] = args.headless
    
    # Determine which sources to run
    if args.source == 'all':
        sources = CrawlerFactory.list_sources()
    else:
        sources = [args.source]
    
    # Create and run crawler runner
    runner = CrawlerRunner(sources, **kwargs)
    
    try:
        asyncio.run(runner.run())
    except KeyboardInterrupt:
        logger.warning(f"")
        logger.warning(f"⚠️  Crawler interrupted by user")
        logger.warning(f"")
        sys.exit(1)
    except Exception as e:
        logger.error(f"")
        logger.error(f"❌ Fatal error: {e}")
        logger.error(f"")
        sys.exit(1)


if __name__ == '__main__':
    main()
