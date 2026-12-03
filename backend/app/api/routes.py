from fastapi import Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import os, csv, io

from database.models import SessionLocal, Round, Prediction
from analysis.statistics import analyse_rounds

app = FastAPI(title='AVIATOR AI ASSISTANT API', version='0.1.0')
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in os.getenv('CORS_ORIGINS', 'http://localhost:5173').split(',')], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

class RoundIn(BaseModel):
    round_id: str = Field(min_length=1, max_length=128)
    multiplier: float = Field(gt=0, le=100000)
    timestamp: datetime | None = None

@app.get('/health')
def health(): return {'status': 'ok'}

@app.get('/rounds')
def list_rounds(limit: int = 500, db: Session = Depends(get_db)):
    rows = db.query(Round).order_by(desc(Round.timestamp)).limit(limit).all()
    return [{'id': r.id, 'round_id': r.round_id, 'multiplier': r.multiplier, 'timestamp': r.timestamp.isoformat()} for r in rows]

@app.post('/rounds', status_code=201)
def add_round(payload: RoundIn, db: Session = Depends(get_db)):
    if db.query(Round).filter(Round.round_id == payload.round_id).first():
        raise HTTPException(409, 'A record with this round ID already exists')
    row = Round(round_id=payload.round_id.strip(), multiplier=float(payload.multiplier), timestamp=payload.timestamp or datetime.utcnow())
    db.add(row); db.commit(); db.refresh(row)
    return {'id': row.id, 'round_id': row.round_id, 'multiplier': row.multiplier, 'timestamp': row.timestamp.isoformat()}

@app.delete('/rounds/{round_id}', status_code=204)
def delete_round(round_id: str, db: Session = Depends(get_db)):
    row = db.query(Round).filter(Round.round_id == round_id).first()
    if not row: raise HTTPException(404, 'Record not found')
    db.delete(row); db.commit()

@app.post('/rounds/import')
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith('.csv'): raise HTTPException(400, 'Upload a CSV file')
    text = (await file.read()).decode('utf-8-sig')
    imported = duplicates = rejected = 0
    for line in csv.DictReader(io.StringIO(text)):
        try:
            rid = (line.get('round_id') or line.get('roundId') or '').strip()
            mult = float(line.get('multiplier') or 0)
            ts = datetime.fromisoformat((line.get('timestamp') or datetime.utcnow().isoformat()).replace('Z', '+00:00'))
            if not rid or mult <= 0 or mult > 100000: raise ValueError()
            if db.query(Round).filter(Round.round_id == rid).first(): duplicates += 1; continue
            db.add(Round(round_id=rid, multiplier=mult, timestamp=ts)); imported += 1
        except Exception: rejected += 1
    db.commit()
    return {'imported': imported, 'duplicates': duplicates, 'rejected': rejected}

@app.get('/rounds/export')
def export_csv(db: Session = Depends(get_db)):
    rows = db.query(Round).order_by(Round.timestamp).all()
    output = io.StringIO(); writer = csv.writer(output)
    writer.writerow(['round_id', 'multiplier', 'timestamp'])
    for r in rows: writer.writerow([r.round_id, r.multiplier, r.timestamp.isoformat()])
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type='text/csv', headers={'Content-Disposition': 'attachment; filename=aviator-rounds.csv'})

@app.get('/analysis')
def analysis(limit: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Round).order_by(Round.timestamp)
    if limit: query = query.limit(limit)
    rows = query.all()
    return analyse_rounds([{'round_id': r.round_id, 'multiplier': r.multiplier, 'timestamp': r.timestamp.isoformat()} for r in rows])
