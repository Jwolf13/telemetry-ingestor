from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, Query
from sqlalchemy.orm import Session

from . import models, schemas, tasks
from .db import get_db
from .auth import get_current_user, create_access_token, hash_password, verify_password

router = APIRouter()

# ------------ Auth ------------
@router.post("/auth/register", response_model=schemas.UserRead, status_code=201)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    exists = db.query(models.User).filter(models.User.username == user.username).first()
    if exists:
        raise HTTPException(status_code=409, detail="Username taken")
    u = models.User(username=user.username, hashed_password=hash_password(user.password))
    db.add(u); db.commit(); db.refresh(u)
    return u

@router.post("/auth/login", response_model=schemas.Token)
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    u = db.query(models.User).filter(models.User.username == user.username).first()
    if not u or not verify_password(user.password, u.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": u.username})
    return schemas.Token(access_token=token)

# -------- Telemetry upload/list --------
@router.post("/telemetry/upload")
async def upload_csv(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    sync: bool = Query(False, description="If true, process CSV synchronously (useful in tests)"),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    content = (await file.read()).decode("utf-8")
    if sync:
        tasks.parse_csv_content(content, user.id, db)   # use SAME session in tests
        return {"accepted": True, "processed": "sync"}
    background.add_task(tasks.parse_csv_content, content, user.id)
    return {"accepted": True, "processed": "async"}

@router.get("/telemetry/", response_model=List[schemas.TelemetryRead])
def list_telemetry(
    limit: int = 50,
    system: Optional[str] = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    q = db.query(models.Telemetry).filter(models.Telemetry.owner_id == user.id)
    if system:
        q = q.filter(models.Telemetry.system == system)
    return q.order_by(models.Telemetry.ts.desc()).limit(limit).all()
