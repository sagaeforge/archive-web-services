---
name: verify_crawler
description: Verifies the crawler and storage integration by running a test crawler via the unified entrypoint.
---

# Verify Crawler Skill

This skill validates that the crawler is operational and can successfully send data to the storage service using the new unified entrypoint architecture.

## Prerequisites
- Python virtual environment with dependencies installed (`make setup`)
- Storage service must be running (`make run-storage` or Docker)

## Usage

Run the verification commands below. This will:
1. Test the BCA crawler with a limited run (dry-run mode first)
2. Test the GeBIZ crawler with a limited run
3. Verify data was saved to storage (if not in dry-run mode)

### Shell Commands

```bash
# 1. Test BCA crawler in dry-run mode (no storage needed)
cd collector
../venv/bin/python main.py bca --limit 10 --dry-run

# Expected output:
# 🎉 Crawling Session Complete!
#    📊 Statistics:
#       - Source: BCA
#       - Total Collected: 37
#       - Successfully Saved: 10
#       - Mode: DRY RUN (no data saved)

# 2. Test GeBIZ crawler in dry-run mode
../venv/bin/python main.py gebiz --limit 5 --dry-run

# 3. If storage is running, test actual data save
# First ensure storage is healthy
curl -f http://localhost:8000/health || (echo "Storage not ready"; exit 1)

# Run BCA crawler with actual storage
../venv/bin/python main.py bca --limit 5

# Verify data in storage
echo "Verifying data in Storage..."
curl -s "http://localhost:8000/projects/?limit=5" | grep "external_reference_id" && echo "✅ SUCCESS: Data found!" || echo "❌ FAILURE: No data found."
```

## Docker Verification

If using Docker:

```bash
# 1. Build collector image
docker build -t crawler-collector ./collector

# 2. Run BCA crawler
docker run --rm \
  --network="host" \
  -e STORAGE_API_URL="http://localhost:8000" \
  crawler-collector bca --limit 10

# 3. Run GeBIZ crawler
docker run --rm \
  --network="host" \
  -e STORAGE_API_URL="http://localhost:8000" \
  crawler-collector gebiz --limit 5

# 4. Verify data
curl -s "http://localhost:8000/projects/?limit=10" | jq '.[] | {id: .external_reference_id, title: .title}'
```

## Available Crawlers

- `bca` - Building & Construction Authority (PDF + Web)
- `gebiz` - Government e-procurement (API + Web)
- `all` - Run all available crawlers sequentially

## Common Options

- `--limit N` - Limit number of items to process
- `--dry-run` - Skip storage operations (for testing)
- `--no-headless` - Run browser with UI (for debugging)
- `--headless` - Run browser in headless mode (default)
