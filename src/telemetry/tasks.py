import csv
from io import StringIO
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from .db import SessionLocal
from . import models

def parse_csv_content(content: str, owner_id: int, db: Optional[Session] = None):
    """
    Parse CSV and insert rows.
    If a DB session is provided (sync/test path), use it.
    Otherwise create/close our own (async/background path).
    """
    own_session = False
    if db is None:
        db = SessionLocal()
        own_session = True
    try:
        reader = csv.DictReader(StringIO(content))
        for row in reader:
            try:
                ts = datetime.fromisoformat(row["ts"])
                system = row["system"]
                metric = row["metric"]
                value = float(row["value"])
            except Exception:
                continue
            rec = models.Telemetry(ts=ts, system=system, metric=metric, value=value, owner_id=owner_id)
            db.add(rec)
        db.commit()
    finally:
        if own_session:
            db.close()
