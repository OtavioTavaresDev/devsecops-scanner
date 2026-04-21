import redis
from rq import Queue
from app.config import settings

redis_conn = redis.from_url(settings.redis_url)
queue = Queue("default", connection=redis_conn)

def enqueue_scan(scan_id: int, repo_url: str):
    from app.models import Scan
    from app.database import SessionLocal
    db = SessionLocal()
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if scan:
        scan.status = "queued"
        db.commit()
    db.close()
    # Caminho correto: módulo 'worker' (worker.py) e função 'run_scan'
    queue.enqueue('worker.run_scan', scan_id, repo_url, job_timeout='10m')
