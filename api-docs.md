# API Documentation

## POST /upload

Accepts a CSV and optional webhook URL. Returns a `request_id` immediately.

### Request
- **Content-Type**: `multipart/form-data`
- **Fields**:
  - `file`: CSV file
  - `webhook_url` (optional): URL to call when processing finishes

### Response
```json
{ "request_id": "uuid", "message": "File accepted. Processing will happen asynchronously." }
```

### Errors
- `400` invalid CSV
- `415` non-CSV file

---

## GET /status/{request_id}

Returns current processing status and progress counts.

### Response
```json
{
  "request_id": "uuid",
  "status": "PENDING|PROCESSING|COMPLETED|FAILED",
  "total_images": 10,
  "processed_images": 10,
  "error_images": 0,
  "output_csv_url": "http://.../files/<request_id>/output.csv"
}
```

---

## Webhook (Bonus)

If `webhook_url` provided during upload, the service POSTs this payload on completion:

```json
{
  "request_id": "uuid",
  "status": "COMPLETED|FAILED",
  "output_csv_url": "http://.../files/<request_id>/output.csv"
}
```

> The service ignores errors while posting to the webhook to avoid blocking completion.
