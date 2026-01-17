#!/usr/bin/env python3
"""
GeBIZ Crawler Entry Point

Usage:
    # Development (visible browser, limited)
    python run_gebiz.py --headless=false --limit=3
    
    # Production (all construction tenders)
    python run_gebiz.py
"""

import asyncio
import sys
from src.crawlers.gebiz_playwright import main

if __name__ == "__main__":
    asyncio.run(main())
