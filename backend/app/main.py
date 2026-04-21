import os
from fastapi import FastAPI, Depends, HTTPException, Header, Request
from fastapi.responses import Response, PlainTextResponse
from sqlalchemy.orm import Session
from typing import List
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

from app import models, schemas
from app.database import engine, get_db
from app.tasks import enqueue_scan
from app.utils.logger import logger
from app.reporting import generate_pdf_report, generate_excel_report, generate_sql_dump

models.Base.metadata.create_all(bind=engine)

ENABLE_DOCS = os.getenv("ENABLE_DOCS", "true").lower() == "true"
API_KEY = os.getenv("API_KEY", "dev-key-change-in-prod")

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="DevSecOps Security Scanner Platform",
    version="1.0.0",
    docs_url="/docs" if ENABLE_DOCS else None,
    redoc_url="/redoc" if ENABLE_DOCS else None,
    openapi_url="/openapi.json" if ENABLE_DOCS else None,
)

app.state.limiter = limiter
app.add_exception_handler(429, _rate_limit_exceeded_handler)

# Dependency para autenticação
def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

@app.post("/scan", response_model=schemas.ScanResponse, status_code=202)
@limiter.limit("5/minute")
def create_scan(
    request: Request,  # Necessário para o slowapi
    scan_request: schemas.ScanRequest,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    """Enfileira uma análise de segurança do repositório informado."""
    db_scan = models.Scan(repo_url=str(scan_request.repo_url), status="pending")
    db.add(db_scan)
    db.commit()
    db.refresh(db_scan)
    logger.info(f"Scan {db_scan.id} created for {scan_request.repo_url}")

    try:
        enqueue_scan(db_scan.id, str(scan_request.repo_url))
    except Exception as e:
        logger.error(f"Failed to enqueue scan {db_scan.id}: {e}")
        db_scan.status = "failed"
        db_scan.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail="Failed to queue scan job")

    return db_scan

@app.get("/scan/{scan_id}", response_model=schemas.ScanResponse)
def get_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    """Retorna o status e resultado de um scan."""
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan

@app.get("/scans", response_model=List[schemas.ScanResponse])
def list_scans(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    """Lista os últimos scans realizados."""
    scans = db.query(models.Scan).order_by(models.Scan.created_at.desc()).offset(skip).limit(limit).all()
    return scans

@app.get("/health")
def health():
    return {"status": "ok"}

# Endpoints de exportação
@app.get("/scan/{scan_id}/export/pdf")
def export_pdf(
    scan_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.status != "completed":
        raise HTTPException(status_code=400, detail="Scan not completed yet")

    scan_dict = {
        "id": scan.id,
        "repo_url": scan.repo_url,
        "status": scan.status,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "updated_at": scan.updated_at.isoformat() if scan.updated_at else None,
        "result": scan.result,
        "error_message": scan.error_message
    }
    pdf_bytes = generate_pdf_report(scan_dict)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=scan_{scan_id}_report.pdf"}
    )

@app.get("/scan/{scan_id}/export/xlsx")
def export_xlsx(
    scan_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    if scan.status != "completed":
        raise HTTPException(status_code=400, detail="Scan not completed yet")

    scan_dict = {
        "id": scan.id,
        "repo_url": scan.repo_url,
        "status": scan.status,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "updated_at": scan.updated_at.isoformat() if scan.updated_at else None,
        "result": scan.result,
        "error_message": scan.error_message
    }
    xlsx_bytes = generate_excel_report(scan_dict)
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=scan_{scan_id}_report.xlsx"}
    )

@app.get("/scan/{scan_id}/export/sql")
def export_sql(
    scan_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(verify_api_key)
):
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    scan_dict = {
        "id": scan.id,
        "repo_url": scan.repo_url,
        "status": scan.status,
        "created_at": scan.created_at.isoformat() if scan.created_at else None,
        "updated_at": scan.updated_at.isoformat() if scan.updated_at else None,
        "result": scan.result,
        "error_message": scan.error_message
    }
    sql_content = generate_sql_dump(scan_dict)
    return PlainTextResponse(
        content=sql_content,
        media_type="application/sql",
        headers={"Content-Disposition": f"attachment; filename=scan_{scan_id}_dump.sql"}
    )
