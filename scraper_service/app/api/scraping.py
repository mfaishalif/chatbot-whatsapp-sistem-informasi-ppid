"""
File: backend/app/api/scraping.py
Deskripsi: Endpoint untuk mengelola proses scraping (Manual, Terjadwal, Target).
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

from sqlmodel import Session
from app.db.database import get_db
from app.rag.scraper_service import jalankan_tugas_scraping
from app.scheduler import scheduler
from app.models.scraping import ScrapingTarget
from app.crud import scraping_target as crud

router = APIRouter()

# Flag global untuk melacak status scraping
SCRAPING_RUNNING = False

@router.get("/scraping/status")
def get_scraping_status():
    """Mengembalikan status proses scraping saat ini."""
    return {"is_scraping": SCRAPING_RUNNING}

# === Target Scraping ===

class ScrapingTargetCreate(BaseModel):
    url: str
    type: str

class ScrapingTargetUpdate(BaseModel):
    url: str
    type: str

class ScrapingRunRequest(BaseModel):
    target_ids: List[int] = []

@router.get("/scraping/targets", response_model=List[ScrapingTarget])
def get_targets(session: Session = Depends(get_db)):
    return crud.get_all_scraping_targets(session)

@router.post("/scraping/targets", response_model=ScrapingTarget)
def create_target(target: ScrapingTargetCreate, session: Session = Depends(get_db)):
    return crud.create_scraping_target(session, url=target.url, type=target.type)

@router.put("/scraping/targets/{target_id}", response_model=ScrapingTarget)
def update_target(target_id: int, target: ScrapingTargetUpdate, session: Session = Depends(get_db)):
    db_target = crud.update_scraping_target(session, target_id=target_id, url=target.url, type=target.type)
    if db_target is None:
        raise HTTPException(status_code=404, detail="Target tidak ditemukan")
    return db_target

@router.delete("/scraping/targets/{target_id}", response_model=ScrapingTarget)
def delete_target(target_id: int, session: Session = Depends(get_db)):
    db_target = crud.delete_scraping_target(session, target_id=target_id)
    if db_target is None:
        raise HTTPException(status_code=404, detail="Target tidak ditemukan")
    return db_target

# === Scraping Manual ===

def _run_manual_scraping(target_ids: List[int] = None):
    """Fungsi wrapper untuk menjalankan scraping manual dengan sesi database sendiri."""
    global SCRAPING_RUNNING
    SCRAPING_RUNNING = True
    try:
        with next(get_db()) as session:
            jalankan_tugas_scraping(session=session, target_ids=target_ids)
    finally:
        SCRAPING_RUNNING = False

@router.post("/scraping/run", status_code=202)
async def run_scraping(
    background_tasks: BackgroundTasks,
    request: ScrapingRunRequest = ScrapingRunRequest(),
):
    """Memicu proses scraping di background untuk semua target atau target yang dipilih."""
    if SCRAPING_RUNNING:
        raise HTTPException(status_code=409, detail="Proses scraping sedang berjalan.")
        
    background_tasks.add_task(_run_manual_scraping, target_ids=request.target_ids)

    message = "Proses scraping untuk semua target dimulai di background."
    if request.target_ids:
        message = f"Proses scraping untuk {len(request.target_ids)} target dimulai di background."

    return {
        "message": message,
    }

# === Scraping Terjadwal ===

class ScheduleRequest(BaseModel):
    """Mendefinisikan body request yang diharapkan untuk membuat jadwal."""
    interval: str # contoh: "daily", "weekly", "monthly"

# Mapping dari nilai interval frontend ke argumen APScheduler
INTERVAL_MAP: Dict[str, Dict[str, int]] = {
    "daily": {"days": 1},
    "weekly": {"weeks": 1},
    "monthly": {"days": 30},
    "semester": {"days": 180},
}

JOB_ID = "scheduled_scraping_job"

def _run_scheduled_scraping(**kwargs):
    """Fungsi wrapper untuk menjalankan job scraping dengan sesi database sendiri."""
    print("Menjalankan job scraping terjadwal...")
    with next(get_db()) as session:
        jalankan_tugas_scraping(session=session)
    print("Job scraping terjadwal selesai.")

@router.post("/scraping/schedule", status_code=201)
async def create_schedule(request: ScheduleRequest):
    """Membuat atau memperbarui jadwal scraping otomatis."""
    if request.interval not in INTERVAL_MAP:
        raise HTTPException(status_code=400, detail="Interval tidak valid.")

    trigger_args = INTERVAL_MAP[request.interval]

    try:
        scheduler.add_job(
            _run_scheduled_scraping,
            trigger='interval',
            id=JOB_ID,
            replace_existing=True,
            kwargs={"interval": request.interval},  # Simpan nama interval di metadata job
            **trigger_args
        )
        job = scheduler.get_job(JOB_ID)
        return {
            "message": f"Jadwal scraping diperbarui untuk berjalan setiap {request.interval}.",
            "job_id": job.id,
            "next_run": job.next_run_time,
            "interval": request.interval
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal menjadwalkan job: {e}")

@router.get("/scraping/schedule")
async def get_schedule():
    """Mengambil detail jadwal scraping saat ini."""
    job = scheduler.get_job(JOB_ID)
    if not job:
        return {"interval": None, "next_run": None}

    # Ambil nama interval langsung dari kwargs job
    interval_str = job.kwargs.get('interval')
    
    return {
        "job_id": job.id,
        "next_run": job.next_run_time,
        "interval": interval_str
    }

@router.delete("/scraping/schedule", status_code=200)
async def delete_schedule():
    """Menghapus jadwal scraping otomatis."""
    try:
        scheduler.remove_job(JOB_ID)
        return {"message": "Jadwal scraping telah dihapus."}
    except Exception as e:
        # APScheduler raise exception jika job tidak ada
        raise HTTPException(status_code=404, detail="Tidak ada job terjadwal yang ditemukan untuk dihapus.")
