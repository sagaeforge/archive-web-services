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

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from crawlers.crawler_factory import CrawlerFactory


async def run_crawler(source: str, **kwargs):
    """
    Run a single crawler.
    
    Args:
        source: Source name
        **kwargs: Crawler configuration
    """
    try:
        crawler = CrawlerFactory.create(source, **kwargs)
        await crawler.run()
        return True
    except Exception as e:
        print(f"❌ Failed to run {source} crawler: {e}")
        return False


async def run_all_crawlers(**kwargs):
    """
    Run all available crawlers sequentially.
    
    Args:
        **kwargs: Crawler configuration
    """
    sources = CrawlerFactory.list_sources()
    print(f"🚀 Running all crawlers: {', '.join(sources)}")
    print()
    
    results = {}
    for source in sources:
        print(f"\n{'='*60}")
        print(f"Starting {source.upper()} crawler")
        print(f"{'='*60}\n")
        
        success = await run_crawler(source, **kwargs)
        results[source] = success
    
    # Print summary
    print(f"\n{'='*60}")
    print("📊 All Crawlers Summary")
    print(f"{'='*60}")
    for source, success in results.items():
        status = "✅ SUCCESS" if success else "❌ FAILED"
        print(f"  {source.upper()}: {status}")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Unified crawler entrypoint',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py gebiz --limit 50
  python main.py bca --dry-run
  python main.py all --limit 100 --no-headless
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
        help='Limit number of items to scrape'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        default=None,
        help='Run browser in headless mode (default for most sources)'
    )
    
    parser.add_argument(
        '--no-headless',
        dest='headless',
        action='store_false',
        help='Run browser with UI (for debugging)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        default=False,
        help='Skip storage operations (testing only)'
    )
    
    args = parser.parse_args()
    
    # Prepare kwargs for crawler
    kwargs = {
        'limit': args.limit,
        'headless': args.headless,
        'dry_run': args.dry_run,
    }
    
    # Run crawler(s)
    if args.source == 'all':
        asyncio.run(run_all_crawlers(**kwargs))
    else:
        asyncio.run(run_crawler(args.source, **kwargs))


if __name__ == '__main__':
    main()
