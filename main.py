from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import ScanHistory
from schemas import ScanOut
from cloudinary_utils import upload_image
from auth import get_current_user
from typing import List

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Aranyani Scan History")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/scans", response_model=ScanOut)
async def save_scan(
    file: UploadFile = File(...),
    scan_type: str   = Form(...),   # "plant" | "disease" | "garden"
    name: str        = Form(...),   # identified name from microservice result
    user_id: str     = Depends(get_current_user),
    db: Session      = Depends(get_db)
):
    image_bytes = await file.read()
    image_url = upload_image(image_bytes, folder=f"aranyani/{scan_type}")

    scan = ScanHistory(
        user_id=user_id,
        image_url=image_url,
        scan_type=scan_type,
        name=name
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan

@app.get("/scans", response_model=List[ScanOut])
def get_scans(
    user_id: str  = Depends(get_current_user),
    db: Session   = Depends(get_db)
):
    return (
        db.query(ScanHistory)
        .filter(ScanHistory.user_id == user_id)
        .order_by(ScanHistory.created_at.desc())
        .all()
    )

@app.delete("/scans/{scan_id}")
def delete_scan(
    scan_id: str,
    user_id: str = Depends(get_current_user),
    db: Session  = Depends(get_db)
):
    scan = db.query(ScanHistory).filter(
        ScanHistory.id == scan_id,
        ScanHistory.user_id == user_id
    ).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    db.delete(scan)
    db.commit()
    return {"message": "Deleted"}

@app.get("/health")
def health():
    return {"status": "ok"}