# Async Image CSV Processor (SDE-1 Assignment Backend)

A FastAPI + RQ (Redis Queue) backend to accept a CSV of products and image URLs, compress images asynchronously by ~50% quality, and produce an output CSV with corresponding output image URLs. Includes a status API and optional webhook notification.

> **Tech Stack**: Python 3.11, FastAPI, SQLAlchemy, RQ (Redis), SQLite (default) / Postgres (optional), Pillow.

## Features
- **Upload API**: Accepts CSV, validates, persists request+rows, enqueues async job -> returns `request_id` immediately.
- **Async Processing**: Worker downloads images, compresses (JPEG @ quality=50, PNG optimized), stores output images, generates output CSV.
- **Status API**: Check request processing state + progress counts + link to created output CSV.
- **Webhook (Bonus)**: Provide `webhook_url` (form field) to receive a POST callback upon completion.
- **Static URLs**: Output files served from `/files/<request_id>/...`

## Quick Start (Local)
1. **Install**:
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # ensure Redis is running locally (e.g., `docker run -p 6379:6379 redis:7-alpine`)
   ```

2. **Run API**:
   ```bash
   uvicorn app.main:app --reload
   ```

3. **Run Worker**:
   ```bash
   rq worker -u "$REDIS_URL" image_jobs
   ```

4. **Test Upload** (using cURL):
   ```bash
   curl -F "file=@sample_input.csv" -F "webhook_url=https://webhook.site/your-id" http://localhost:8000/upload
   ```

5. **Check Status**:
   ```bash
   curl http://localhost:8000/status/<request_id>
   ```

## CSV Format
Input CSV headers (case/space variants tolerated):
- `S. No.`
- `Product Name`
- `Input Image Urls` (comma-separated list)

**Output CSV** adds `Output Image Urls` preserving input order.

## Environment
- `DATABASE_URL`: e.g., `sqlite:///./data.db` (default) or `postgresql+psycopg://user:pass@host/db`
- `REDIS_URL`: e.g., `redis://localhost:6379/0`
- `BASE_URL`: used to build public URLs for files (default `http://localhost:8000`)

## LLD (Summary)
- **API Service (FastAPI)**: receives upload, persists data, returns `request_id`, exposes status + static files.
- **DB (SQLAlchemy)**: `processing_requests` ↔ `products` ↔ `images` (tracks per-image state).
- **Queue (RQ + Redis)**: background worker executes `process_request(request_id)`.
- **Image Service**: downloads & compresses via Pillow; saves to storage; builds public URLs.
- **Webhook Module**: optional POST `{request_id, status, output_csv_url}` to caller-supplied URL.

See `lld.md` and `api-docs.md` for detailed design and API specs.

## Postman
Import `postman_collection.json` to test endpoints quickly.

## Notes
- For PNGs we apply optimization; for stronger size reduction convert to JPEG (trade-off transparency).
- This repo avoids the forbidden keyword per the instructions.
