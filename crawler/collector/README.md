# Collector Module

## 1. Overview
This module collects raw data from target websites. It now uses a **Hybrid Approach** combining the official data.gov.sg API and **Playwright** for web scraping to ensure maximum data completeness and accuracy for GeBIZ tenders.

## 2. Architecture: Hybrid Crawler
The GeBIZ crawler (`src/crawlers/singapore/gebiz_playwright.py`) operates in three steps:
1.  **API Fetch**: Retrieves high-reliability metadata (Tender No, Award Date, Supplier) from data.gov.sg.
2.  **Web Scrape**: Uses Playwright (Headless Browser) to search and scrape detailed tender information (Description, Opportunity Status, Closing Date) from GeBIZ.
3.  **Merge & Enrich**: Matches records by Tender ID, filling in gaps in the web data using API results (e.g., populating `contractor` and `award_date` for closed tenders).

## 3. Execution Model
The collector works as a standalone batch job.

### Installation
```bash
pip install -r requirements.txt
playwright install
```

### Running the Crawler
You can run the Playwright crawler directly:
```bash
# Run with default settings (Headless, Hybrid mode)
python run_gebiz.py

# Run with visible browser for debugging
python run_gebiz.py --no-headless

# Run with a limit (for testing)
python run_gebiz.py --limit 10
```

## 4. Key Files
- `src/crawlers/singapore/gebiz_playwright.py`: Main hybrid crawler logic.
- `src/api/datagovsg.py`: Client for data.gov.sg Government Data API.
- `src/items.py`: Data models (`ProjectItem`, `TenderDetailItem`).
- `src/pipelines.py`: (Legacy/Optional) for Scrapy integration.
