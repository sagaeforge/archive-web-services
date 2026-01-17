---
name: verify_crawler
description: Verifies the crawler and storage integration by running a test spider via Docker.
---

# Verify Crawler Skill

This skill validates that the crawler is operational and can successfully send data to the storage service.

## Prerequisites
- Docker and Docker Compose must be installed.
- Storage service must be running (`make up`).

## Usage

Run the verification script provided below. This script will:
1. Build the collector Docker image.
2. Run the `gebiz` spider (limited run).
3. Check the Storage API to confirm data was received.

### Shell Command

```bash
# 1. Ensure Storage is healthy
curl -f http://localhost:8000/health || (echo "Storage not ready"; exit 1)

# 2. Build and Run Collector (targeting GeBIZ)
# We override the STORAGE_API_URL to point to the host's localhost (host.docker.internal or equivalent)
# Since we are on Mac, host.docker.internal works for accessing host ports.
docker build -t crawler-collector ./collector

echo "Running Spider..."
docker run --rm \
  --network="host" \
  -e STORAGE_API_URL="http://localhost:8000/projects/" \
  crawler-collector crawl gebiz -s CLOSESPIDER_ITEMCOUNT=5

# 3. Verify Data
echo "Verifying data in Storage..."
curl -s "http://localhost:8000/projects/?limit=5" | grep "project_id" && echo "SUCCESS: Data found!" || echo "FAILURE: No data found."
```
