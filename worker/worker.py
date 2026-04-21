import os
import shutil
import tempfile
import subprocess
from typing import Dict, Any
from datetime import datetime

from rq import get_current_job
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import redis

from scanner import SecurityScanner
from utils.logger import logger

# Configurações a partir de variáveis de ambiente
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./scanner.db")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

# Engine do banco (importa models dinamicamente para evitar circular)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def update_scan_status(scan_id: int, status: str, result: Dict[str, Any] = None, error: str = None):
    """Atualiza o registro do scan no banco de dados."""
    # Importa models aqui para evitar dependência circular com worker container
    from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
    from sqlalchemy.sql import func
    from sqlalchemy.ext.declarative import declarative_base
    Base = declarative_base()

    class Scan(Base):
        __tablename__ = "scans"
        id = Column(Integer, primary_key=True)
        repo_url = Column(String)
        status = Column(String, default="pending")
        created_at = Column(DateTime, server_default=func.now())
        updated_at = Column(DateTime, onupdate=func.now())
        result = Column(JSON, nullable=True)
        error_message = Column(Text, nullable=True)

    db = SessionLocal()
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if scan:
        scan.status = status
        if result:
            scan.result = result
        if error:
            scan.error_message = error
        db.commit()
        logger.info(f"Scan {scan_id} updated to status '{status}'")
    else:
        logger.error(f"Scan {scan_id} not found")
    db.close()

def run_scan(scan_id: int, repo_url: str):
    """Job principal executado pelo worker."""
    logger.info(f"Starting scan {scan_id} for repo: {repo_url}")
    update_scan_status(scan_id, "running")

    temp_dir = tempfile.mkdtemp(prefix="repo_")
    try:
        # Clonar repositório
        logger.info(f"Cloning {repo_url} into {temp_dir}")
        clone_result = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, temp_dir],
            capture_output=True,
            text=True,
            timeout=120
        )
        if clone_result.returncode != 0:
            error_msg = f"Git clone failed: {clone_result.stderr}"
            logger.error(error_msg)
            update_scan_status(scan_id, "failed", error=error_msg)
            return

        # Executar scanners
        scanner = SecurityScanner(temp_dir)
        scan_result = scanner.run()
        logger.info(f"Scan {scan_id} completed with {len(scan_result['vulnerabilities'])} vulnerabilities")

        update_scan_status(scan_id, "completed", result=scan_result)

    except Exception as e:
        logger.exception(f"Scan {scan_id} failed with exception")
        update_scan_status(scan_id, "failed", error=str(e))
    finally:
        # Limpeza
        shutil.rmtree(temp_dir, ignore_errors=True)
