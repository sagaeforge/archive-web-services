# Crawler Architecture Documentation

본 프로젝트는 **Base Crawler 패턴**을 사용하여 재사용 가능하고 확장 가능한 크롤러 아키텍처를 구현합니다.

## 1. Architecture Overview

```mermaid
graph TD
    A[main.py Entrypoint] --> B[CrawlerFactory]
    B --> C[BaseCrawler]
    C --> D[GeBIZCrawler]
    C --> E[BCACrawler]
    C --> F[Future Crawlers...]
    
    D --> G[Playwright Browser]
    E --> G
    F --> G
    
    D --> H[Storage API]
    E --> H
    F --> H
    
    H --> I[(PostgreSQL)]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style A fill:#bfb,stroke:#333,stroke-width:2px
```

## 2. Core Components

### 2.1 BaseCrawler (Abstract Base Class)

**Location**: `collector/src/crawlers/base_crawler.py`

**Purpose**: 모든 크롤러의 공통 기능을 제공하는 추상 기반 클래스

**Key Features**:
- Browser lifecycle management (Playwright)
- Storage client integration
- Logging and statistics tracking
- Dry-run mode support
- Common date parsing utilities

**Abstract Methods**:
```python
async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
    """Source-specific scraping logic - must be implemented by subclasses"""
    pass
```

**Concrete Methods**:
- `run()` - Main execution flow
- `save_projects()` - Save to storage API
- `print_summary()` - Print session statistics
- `parse_date()` - Parse various date formats

### 2.2 CrawlerFactory (Factory Pattern)

**Location**: `collector/src/crawlers/crawler_factory.py`

**Purpose**: 크롤러 인스턴스 생성 및 관리

**Key Methods**:
```python
# Create crawler instance
crawler = CrawlerFactory.create('bca', limit=50, dry_run=True)

# List available sources
sources = CrawlerFactory.list_sources()

# Register new crawler
CrawlerFactory.register('lta', LTACrawler)
```

### 2.3 Configuration

**Location**: `collector/src/config.py`

**Purpose**: 중앙화된 크롤러 설정

**Per-Source Settings**:
```python
CRAWLER_CONFIG = {
    'gebiz': {
        'source_name': 'GeBIZ',
        'max_concurrent_pages': 1,  # GeBIZ has strict limits
        'default_headless': True,
    },
    'bca': {
        'source_name': 'BCA',
        'max_concurrent_pages': 5,  # BCA is more lenient
        'default_headless': True,
    }
}
```

### 2.4 Unified Entrypoint

**Location**: `collector/main.py`

**Purpose**: 모든 크롤러를 위한 통합 CLI 인터페이스

**Usage**:
```bash
# Run single crawler
python main.py bca --limit 50

# Run with browser UI
python main.py gebiz --no-headless --limit 10

# Dry-run mode
python main.py bca --dry-run

# Run all crawlers
python main.py all --limit 100
```

## 3. Source-Specific Crawlers

### 3.1 GeBIZCrawler

**Location**: `collector/src/crawlers/singapore/gebiz_playwright.py`

**Data Sources**:
1. data.gov.sg API (tender metadata)
2. GeBIZ website (detailed information)

**Key Features**:
- Hybrid API + web scraping approach
- Multi-keyword search
- Open/Closed tender tabs
- Pagination support
- Data matching and enrichment

**Limitations**:
- `max_concurrent_pages = 1` (strict GeBIZ limitation)
- Cannot open multiple browser tabs simultaneously

### 3.2 BCACrawler

**Location**: `collector/src/crawlers/singapore/bca_playwright.py`

**Data Sources**:
1. BCA awarded projects PDF
2. BCA website (if available)

**Key Features**:
- PDF parsing using pdfplumber
- Direct PDF download
- Fallback to page navigation
- Table extraction from PDFs

**Advantages**:
- `max_concurrent_pages = 5` (more lenient)
- Can handle multiple browser tabs

## 4. Data Flow

```mermaid
sequenceDiagram
    participant CLI as main.py
    participant Factory as CrawlerFactory
    participant Crawler as Source Crawler
    participant Browser as Playwright
    participant API as Storage API
    participant DB as PostgreSQL

    CLI->>Factory: create('bca', limit=50)
    Factory->>Crawler: BCACrawler(...)
    CLI->>Crawler: run()
    Crawler->>Browser: launch()
    Crawler->>Browser: scrape_data()
    Browser-->>Crawler: List[ProjectItem]
    Crawler->>API: save_projects()
    API->>DB: upsert
    Crawler->>CLI: print_summary()
```

## 5. Adding New Sources

### Step-by-Step Guide

**1. Create Crawler Class**

```python
# collector/src/crawlers/singapore/lta_playwright.py
from src.crawlers.base_crawler import BaseCrawler
from src.items import ProjectItem

class LTACrawler(BaseCrawler):
    def __init__(self, headless=True, limit=None, dry_run=False, max_concurrent_pages=3):
        super().__init__(
            source='LTA',
            headless=headless,
            limit=limit,
            dry_run=dry_run,
            max_concurrent_pages=max_concurrent_pages
        )
    
    async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
        # LTA-specific scraping logic
        projects = []
        page = await browser.new_page()
        
        try:
            # Navigate and scrape
            await page.goto("https://www.lta.gov.sg/...")
            # ... scraping logic ...
        finally:
            await page.close()
        
        return projects
```

**2. Register in Factory**

```python
# collector/src/crawlers/crawler_factory.py
from src.crawlers.singapore.lta_playwright import LTACrawler

class CrawlerFactory:
    _crawlers = {
        'gebiz': GeBIZCrawler,
        'bca': BCACrawler,
        'lta': LTACrawler,  # Add new crawler
    }
```

**3. Add Configuration**

```python
# collector/src/config.py
CRAWLER_CONFIG = {
    # ... existing configs ...
    'lta': {
        'source_name': 'LTA',
        'max_concurrent_pages': 3,
        'default_headless': True,
    }
}
```

**4. Update Exports**

```python
# collector/src/crawlers/singapore/__init__.py
from .lta_playwright import LTACrawler

__all__ = ['GeBIZCrawler', 'BCACrawler', 'LTACrawler']
```

**5. Use Immediately**

```bash
python main.py lta --limit 50
```

## 6. Best Practices

### 6.1 Error Handling

```python
async def scrape_data(self, browser: Browser) -> List[ProjectItem]:
    projects = []
    page = await browser.new_page()
    
    try:
        # Scraping logic with proper error handling
        await page.goto(url)
        await page.wait_for_load_state("networkidle")
        
        # Extract data
        elements = await page.query_selector_all('.item')
        for element in elements:
            try:
                project = self.parse_element(element)
                projects.append(project)
            except Exception as e:
                logger.warning(f"Failed to parse element: {e}")
                continue
                
    except Exception as e:
        logger.error(f"Failed to scrape data: {e}")
    finally:
        await page.close()
    
    return projects
```

### 6.2 Logging

```python
# Use structured logging
logger.info(f"📄 Scraping {source} data")
logger.info(f"   Found {len(items)} items")
logger.warning(f"   Failed to parse {failed_count} items")
logger.error(f"   Critical error: {error}")
```

### 6.3 Configuration

```python
# Use config for source-specific settings
config = CRAWLER_CONFIG.get(self.source.lower(), {})
max_pages = config.get('max_concurrent_pages', 1)
timeout = config.get('timeout', 30000)
```

## 7. Testing

### 7.1 Dry-Run Mode

```bash
# Test without saving to storage
python main.py bca --dry-run --limit 10
```

### 7.2 Browser UI Mode

```bash
# Debug with visible browser
python main.py gebiz --no-headless --limit 5
```

### 7.3 Limited Runs

```bash
# Test with small dataset
python main.py bca --limit 10
```

## 8. Deployment

### 8.1 Docker

```dockerfile
# Dockerfile already configured for Playwright
FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

# Use main.py as entrypoint
ENTRYPOINT ["python", "main.py"]
CMD ["gebiz", "--limit", "100"]
```

### 8.2 Kubernetes CronJob

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: gebiz-crawler
spec:
  schedule: "0 */6 * * *"  # Every 6 hours
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: crawler
            image: crawler-collector:latest
            args: ["gebiz", "--limit", "1000"]
            env:
            - name: STORAGE_API_URL
              value: "http://storage-service:8000"
          restartPolicy: OnFailure
```

## 9. Monitoring

### 9.1 Statistics

Each crawler run provides detailed statistics:
```
🎉 Crawling Session Complete!
   📊 Statistics:
      - Source: BCA
      - Total Collected: 37
      - Successfully Saved: 37
      - Skipped/Failed: 0
      - Duration: 5.34 seconds
```

### 9.2 Logging

All operations are logged with structured format:
```
2026-01-18 09:57:09,957 [INFO] 🚀 Starting BCA Crawler
2026-01-18 09:57:09,957 [INFO]    Headless: True
2026-01-18 09:57:09,957 [INFO]    Limit: 10
2026-01-18 09:57:09,957 [INFO]    Max Concurrent Pages: 5
```

## 10. Troubleshooting

### Common Issues

**Issue**: Browser fails to launch
- **Solution**: Ensure Playwright browsers are installed: `playwright install chromium`

**Issue**: Storage API connection failed
- **Solution**: Check `STORAGE_API_URL` environment variable and ensure storage service is running

**Issue**: PDF parsing returns empty results
- **Solution**: Check PDF URL is accessible and table structure hasn't changed

**Issue**: Rate limiting or blocking
- **Solution**: Adjust `max_concurrent_pages` in config or add delays between requests
