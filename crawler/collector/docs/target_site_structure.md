# Target Site Structure & Selectors

이 문서는 크롤러가 수집하는 대상 사이트의 DOM 구조와 사용된 CSS Selector를 기록합니다. 
사이트 구조 변경 시 이 문서를 먼저 업데이트하고 Spider를 수정하세요.

## 1. GeBIZ (Singapore Government Procurement)
- **URL**: `https://www.gebiz.gov.sg/`
- **Method**: Playwright (Dynamic Content)
- **List Item Container**: `.formRepeat_MAIN > .row`
- **Fields**:
    - **Title**: `.commandLink_TITLE-BLUE`
    - **Ref No**: Container Text Parsing (Regex: `(Tender|Quotation) - (RefNo)`)
    - **Published Date**: Label "Published" next sibling
    - **Closing Date**: Div text containing "Closing on"
    - **Detail Link**: Title `href`

## 2. LTA (Land Transport Authority)
- **URL**: `https://www.lta.gov.sg/.../tenders_contracts.html`
- **Method**: Scrapy Standard (Static)
- **List Item Container**: `.p-5.border` (must contain `.description` or "Contract Ref.")
- **Fields**:
    - **Title**: `h5.description`
    - **Ref No**: `p` tag containing "Contract Ref."
    - **Published Date**: Label "Published Date:" next sibling
    - **Closing Date**: Label "Closing Date/Time:" next sibling
    - **Documents**: `a[href$='.pdf']` inside the container

## 3. PUB (Public Utilities Board)
- **URL**: `https://www.pub.gov.sg/.../Upcoming-Tenders`
- **Method**: Scrapy Standard (Static Table)
- **List Item Container**: `table.table.table-striped tbody tr`
- **Fields**:
    - **Date (Expected)**: `td:nth-child(2)`
    - **Title**: `td:nth-child(3)`
    - **Contact**: `td:nth-child(6)`
    - **Department**: `td:nth-child(7)`

## 4. BCA (Building and Construction Authority)
- **URL**: `https://www1.bca.gov.sg/procurement`
- **Status**: Active tenders are on **GeBIZ**.
- **Strategy**: Scrape "Awarded Projects" PDFs if available on the procurement page. Main data collection happens via GeBIZ spider filtering for Agency="BCA".

## 5. Maintenance Guide
- **GeBIZ Search**: GeBIZ는 기본적으로 검색창(`input[id*='searchBar']`)을 통해 리스트에 접근합니다. Playwright로 "construction" 키워드 입력 후 엔터 처리 로직이 필요할 수 있습니다.
- **Block Blocking**: 정부 사이트는 봇 탐지가 엄격할 수 있으므로 `DOWNLOAD_DELAY`를 2초 이상 유지하고, User-Agent를 주기적으로 변경하는 미들웨어를 고려하세요.
