# Agrisync Report Generator

Production-grade PDF report generation microservice using FastAPI, WeasyPrint, and Cloudflare R2.

## Features

- Generate branded PDF reports from JSON payloads
- Support for tables, charts (bar, line, pie, donut), and metrics
- Flexible layout system
- Upload to Cloudflare R2 storage
- List R2 objects with pagination

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your R2 credentials

# Run server
cd src
uvicorn main:app --reload --host 0.0.0.0 --port 8000
