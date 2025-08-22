from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.models import ProcessingRequest, Product, Image, RequestStatus, ImageStatus

router = APIRouter(prefix="/status", tags=["Status"])

@router.get("/{request_id}")
def get_status(request_id: str):
    db: Session = SessionLocal()
    try:
        req = db.get(ProcessingRequest, request_id)
        if not req:
            raise HTTPException(status_code=404, detail="Request ID not found.")
        total_images = db.query(Image).join(Product).filter(Product.request_id==request_id).count()
        done_images = db.query(Image).join(Product).filter(Product.request_id==request_id, Image.status==ImageStatus.DONE).count()
        error_images = db.query(Image).join(Product).filter(Product.request_id==request_id, Image.status==ImageStatus.ERROR).count()
        return {
            "request_id": req.id,
            "status": req.status.value,
            "total_images": total_images,
            "processed_images": done_images,
            "error_images": error_images,
            "output_csv_url": req.output_csv_path
        }
    finally:
        db.close()
