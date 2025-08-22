import os, csv
from typing import List
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.models import ProcessingRequest, Product, Image, RequestStatus, ImageStatus
from app.services.image_processing import download_image, compress_image, save_output
from app.config import STORAGE_DIR, BASE_URL
from app.services.webhook import notify_webhook

# Ensure tables exist
Base.metadata.create_all(bind=engine)

def build_public_url(path: str) -> str:
    # Expose via /files route
    # path ends with .../storage/<request_id>/outputs/<file>
    parts = path.replace("\\","/").split("/storage/")
    if len(parts) >= 2:
        sub = parts[1]
        return f"{BASE_URL}/files/{sub}"
    return path

def write_output_csv(db: Session, request: ProcessingRequest) -> str:
    out_dir = os.path.join(STORAGE_DIR, request.id)
    os.makedirs(out_dir, exist_ok=True)
    out_csv = os.path.join(out_dir, "output.csv")
    # Collect by product serial order
    products = db.query(Product).filter(Product.request_id==request.id).order_by(Product.serial_number).all()
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["S. No.", "Product Name", "Input Image Urls", "Output Image Urls"])
        for p in products:
            imgs = sorted(p.images, key=lambda im: im.order_index)
            input_urls = ", ".join([im.input_url for im in imgs])
            output_urls = ", ".join([im.output_url or "" for im in imgs])
            writer.writerow([p.serial_number, p.product_name, input_urls, output_urls])
    return out_csv

def process_request(request_id: str):
    db = SessionLocal()
    try:
        req = db.get(ProcessingRequest, request_id)
        if not req:
            return
        req.status = RequestStatus.PROCESSING
        db.commit()
        for product in db.query(Product).filter(Product.request_id==request_id).all():
            for im in db.query(Image).filter(Image.product_id==product.id).order_by(Image.order_index).all():
                try:
                    im.status = ImageStatus.PROCESSING
                    db.commit()
                    content = download_image(im.input_url)
                    comp, ext = compress_image(content)
                    filename = f"{product.serial_number}_{im.order_index+1}{ext}"
                    path = save_output(request_id, filename, comp)
                    im.output_url = build_public_url(path)
                    im.status = ImageStatus.DONE
                except Exception as e:
                    im.status = ImageStatus.ERROR
                    im.error = str(e)
                finally:
                    db.commit()
        # Generate output CSV
        out_csv_path = write_output_csv(db, req)
        req.output_csv_path = build_public_url(out_csv_path)
        # If any image errored, mark FAILED else COMPLETED
        any_error = db.query(Image).filter(Image.product_id.in_([p.id for p in req.products]), Image.status==ImageStatus.ERROR).first() is not None
        req.status = RequestStatus.FAILED if any_error else RequestStatus.COMPLETED
        db.commit()
        # Webhook notify
        if req.webhook_url:
            notify_webhook(req.webhook_url, {
                "request_id": req.id,
                "status": req.status.value,
                "output_csv_url": req.output_csv_path
            })
    finally:
        db.close()
