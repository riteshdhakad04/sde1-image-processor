import json, requests

def notify_webhook(url: str, payload: dict) -> None:
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception:
        # Swallow errors; status API still shows final status
        pass
