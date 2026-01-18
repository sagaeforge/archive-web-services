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


async def run_crawler(source: str, **kwargs):
    """
    Run a single crawler.
    
    Args:
        source: Source name
        **kwargs: Crawler configuration
    """
    logger.info(f"")
    logger.info(f"{'='*70}")
    logger.info(f"🚀 STARTING CRAWLER: {source.upper()}")
    logger.info(f"{'='*70}")
    logger.info(f"Configuration:")
    logger.info(f"  - Source: {source}")
    logger.info(f"  - Limit: {kwargs.get('limit', 'None')}")
    logger.info(f"  - Headless: {kwargs.get('headless', 'Default (False)')}")
    logger.info(f"  - Dry Run: {kwargs.get('dry_run', False)}")
    logger.info(f"{'='*70}")
    logger.info(f"")
    
    try:
        crawler = CrawlerFactory.create(source, **kwargs)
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


async def run_all_crawlers(**kwargs):
    """
    Run all available crawlers sequentially.
    
    Args:
        **kwargs: Crawler configuration
    """
    sources = CrawlerFactory.list_sources()
    
    logger.info(f"")
    logger.info(f"{'='*70}")
    logger.info(f"🚀 RUNNING ALL CRAWLERS")
    logger.info(f"{'='*70}")
    logger.info(f"Sources: {', '.join(sources)}")
    logger.info(f"Configuration:")
    logger.info(f"  - Limit: {kwargs.get('limit', 'None')}")
    logger.info(f"  - Headless: {kwargs.get('headless', 'Default (False)')}")
    logger.info(f"  - Dry Run: {kwargs.get('dry_run', False)}")
    logger.info(f"{'='*70}")
    logger.info(f"")
    
    results = {}
    for i, source in enumerate(sources, 1):
        logger.info(f"")
        logger.info(f"{'─'*70}")
        logger.info(f"📍 Progress: {i}/{len(sources)} - Starting {source.upper()}")
        logger.info(f"{'─'*70}")
        logger.info(f"")
        
        success = await run_crawler(source, **kwargs)
        results[source] = success
        
        if not success:
            logger.warning(f"⚠️  {source.upper()} failed, continuing with next crawler...")
    
    # Print summary
    logger.info(f"")
    logger.info(f"{'='*70}")
    logger.info(f"📊 ALL CRAWLERS SUMMARY")
    logger.info(f"{'='*70}")
    
    success_count = sum(1 for s in results.values() if s)
    total_count = len(results)
    
    logger.info(f"Total: {total_count} crawlers")
    logger.info(f"Success: {success_count}")
    logger.info(f"Failed: {total_count - success_count}")
    logger.info(f"")
    logger.info(f"Results:")
    
    for source, success in results.items():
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
    
    # Run crawler(s)
    try:
        if args.source == 'all':
            asyncio.run(run_all_crawlers(**kwargs))
        else:
            asyncio.run(run_crawler(args.source, **kwargs))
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
