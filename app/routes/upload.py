from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from sqlalchemy.orm import Session
from uuid import uuid4
from app.database import SessionLocal, engine, Base
from app.models.models import ProcessingRequest, Product, Image
from app.services.csv_utils import validate_and_parse_csv
from app.workers.processor import get_queue
from app.services.request_service import process_request

router = APIRouter(prefix="/upload", tags=["Upload"])

# Ensure tables exist
Base.metadata.create_all(bind=engine)

@router.post("")
async def upload_csv(file: UploadFile = File(...), webhook_url: str | None = Form(default=None)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted.")
    content = await file.read()
    try:
        rows = validate_and_parse_csv(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"CSV validation error: {e}")
    request_id = str(uuid4())
    db: Session = SessionLocal()
    try:
        req = ProcessingRequest(id=request_id, webhook_url=webhook_url)
        db.add(req)
        db.flush()
        for row in rows:
            p = Product(request_id=request_id, serial_number=row["serial_number"], product_name=row["product_name"])
            db.add(p)
            db.flush()
            for idx, url in enumerate(row["input_urls"]):
                db.add(Image(product_id=p.id, order_index=idx, input_url=url))
        db.commit()
    finally:
        db.close()

    # Enqueue async job
    q = get_queue()
    q.enqueue(process_request, request_id)

    return {"request_id": request_id, "message": "File accepted. Processing will happen asynchronously."}
