from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.config import STORAGE_DIR
from app.routes.upload import router as upload_router
from app.routes.status import router as status_router

app = FastAPI(title="Async Image CSV Processor", version="1.0.0")

# Mount static files for serving outputs
app.mount("/files", StaticFiles(directory=STORAGE_DIR), name="files")

app.include_router(upload_router)
app.include_router(status_router)

@app.get("/health")
def health():
    return {"ok": True}
