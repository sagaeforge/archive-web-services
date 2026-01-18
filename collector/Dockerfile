# Use official Playwright image which includes Python and Browsers
FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy

WORKDIR /app

# Install system dependencies if any additional ones are needed (optional)
# RUN apt-get update && apt-get install -y ...

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default entrypoint runs the hybrid crawler
ENTRYPOINT ["python", "run_gebiz.py"]
# Arguments can be passed to CMD (e.g., --limit 10)
CMD []
