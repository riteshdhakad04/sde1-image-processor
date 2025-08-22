# Low-Level Design

```mermaid
flowchart LR
  subgraph Client
    U[User]
    PM[Postman / Script]
  end

  subgraph API[FastAPI Service]
    UP[/POST /upload/ ]
    ST[/GET /status/{id}/ ]
    FS[(Static Files /files)]
  end

  subgraph DB[(SQL DB)]
    PR[(processing_requests)]
    P[(products)]
    I[(images)]
  end

  subgraph Queue[RQ + Redis]
    Q[(image_jobs queue)]
    W[Worker]
  end

  U -->|CSV file| UP
  PM --> ST

  UP -->|persist| DB
  UP -->|enqueue request_id| Q

  Q --> W
  W -->|download+compress| FS
  W -->|update rows| DB
  W -->|generate output.csv| FS
  W -->|optional webhook| C1[Client Webhook]

  ST -->|read status| DB
  ST -->|serve links| FS
```

## Components

### Upload API
- Validates CSV format and required headers.
- Creates `processing_requests` row with `PENDING` status, and child `products` + `images` rows.
- Enqueues background job `process_request(request_id)`.

### Worker
- Transitions request to `PROCESSING`.
- Sequentially downloads and compresses each image:
  - JPEG: saves with `quality=50`.
  - PNG: saves optimized PNG (or convert to JPEG if needed).
- Stores files under `storage/<request_id>/outputs/` and records their public URLs.
- Generates `output.csv` (same ordering), updates request with file URL.
- Sets status `COMPLETED` unless any image errored (`FAILED`).
- Emits webhook if `webhook_url` is present.

### Status API
- Aggregates counts (`total`, `processed`, `error`) and returns current `status` plus `output_csv_url` if ready.

### Static Files
- Mounted at `/files` so callers can fetch output images and CSV.

### Database Schema
- `processing_requests(id, status, created_at, updated_at, webhook_url, output_csv_path, error)`
- `products(id, request_id, serial_number, product_name)`
- `images(id, product_id, order_index, input_url, output_url, status, error)`
