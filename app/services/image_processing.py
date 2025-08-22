import os, io, requests
from PIL import Image as PILImage
from typing import Tuple
from app.config import STORAGE_DIR

def download_image(url: str) -> bytes:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    return resp.content

def compress_image(content: bytes) -> Tuple[bytes, str]:
    # Returns (compressed_bytes, ext)
    with PILImage.open(io.BytesIO(content)) as im:
        fmt = (im.format or "JPEG").upper()
        # Convert mode for JPEG
        if fmt in ("JPEG", "JPG"):
            rgb = im.convert("RGB")
            out = io.BytesIO()
            # 50% quality
            rgb.save(out, format="JPEG", quality=50, optimize=True)
            return out.getvalue(), ".jpg"
        elif fmt == "PNG":
            # Reduce by converting to PNG with optimization; optional convert to JPEG for stronger compression
            out = io.BytesIO()
            im.save(out, format="PNG", optimize=True)
            return out.getvalue(), ".png"
        else:
            # Fallback to JPEG
            rgb = im.convert("RGB")
            out = io.BytesIO()
            rgb.save(out, format="JPEG", quality=50, optimize=True)
            return out.getvalue(), ".jpg"

def save_output(request_id: str, filename: str, data: bytes) -> str:
    out_dir = os.path.join(STORAGE_DIR, request_id, "outputs")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, filename)
    with open(path, "wb") as f:
        f.write(data)
    return path
