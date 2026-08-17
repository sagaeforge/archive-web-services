"""
Crawler Configuration

Centralized configuration for all crawlers.
"""

# Crawler-specific settings
CRAWLER_CONFIG = {
    'gebiz': {
        'source_name': 'GeBIZ',
        'max_concurrent_pages': 1,  # GeBIZ has strict limits
        'default_headless': True,
        'default_limit': None,
    },
    'bca': {
        'source_name': 'BCA',
        'max_concurrent_pages': 5,  # BCA is more lenient
        'default_headless': True,
        'default_limit': None,
    },
}

# Storage API configuration
STORAGE_API_URL = "http://localhost:8000"

# Browser settings
BROWSER_TIMEOUT = 60000  # 60 seconds
NAVIGATION_TIMEOUT = 30000  # 30 seconds
