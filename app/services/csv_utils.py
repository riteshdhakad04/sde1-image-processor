from typing import List, Tuple
import csv, io, re

REQUIRED_HEADERS = ["S. No.", "Product Name", "Input Image Urls"]

def validate_and_parse_csv(content: bytes) -> List[dict]:
    text = content.decode("utf-8", errors="ignore")
    # Try to detect delimiter by csv.Sniffer; fall back to comma
    sniffer = csv.Sniffer()
    try:
        dialect = sniffer.sniff(text.splitlines()[0])
    except Exception:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(text), dialect=dialect)
    headers = [h.strip() for h in reader.fieldnames or []]
    # allow flexible header names by normalization
    def norm(h): return re.sub(r"\s+", " ", h or "").strip().lower()
    norm_headers = list(map(norm, headers))
    expected = [norm(h) for h in REQUIRED_HEADERS]
    for eh in expected:
        if eh not in norm_headers:
            raise ValueError(f"Missing required header: {eh}")
    rows = []
    for row in reader:
        sn = (row.get("S. No.") or row.get("S.No.") or row.get("Serial Number") or row.get("S No") or "").strip()
        pn = (row.get("Product Name") or row.get("Product") or "").strip()
        urls = (row.get("Input Image Urls") or row.get("Input URLs") or "").strip()
        if not sn or not pn or not urls:
            # skip empty lines
            continue
        # split comma-separated urls, remove spaces
        url_list = [u.strip() for u in urls.split(",") if u.strip()]
        if not url_list:
            raise ValueError(f"No valid image URLs found for product {pn}")
        try:
            sn_int = int(str(sn).strip())
        except Exception:
            raise ValueError(f"Serial Number must be integer, got: {sn}")
        rows.append({
            "serial_number": sn_int,
            "product_name": pn,
            "input_urls": url_list
        })
    if not rows:
        raise ValueError("CSV contains no valid data rows.")
    return rows
