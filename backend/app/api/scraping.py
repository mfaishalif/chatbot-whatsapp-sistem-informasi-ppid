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

# === Scraping Targets ===

class ScrapingTargetCreate(BaseModel):
    url: str
    type: str

class ScrapingTargetUpdate(BaseModel):
    url: str
    type: str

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
        raise HTTPException(status_code=404, detail="Target not found")
    return db_target

@router.delete("/scraping/targets/{target_id}", response_model=ScrapingTarget)
def delete_target(target_id: int, session: Session = Depends(get_db)):
    db_target = crud.delete_scraping_target(session, target_id=target_id)
    if db_target is None:
        raise HTTPException(status_code=404, detail="Target not found")
    return db_target

# === Manual Scraping ===

def _run_manual_scraping():
    """Wrapper function to run manual scraping with its own database session."""
    with next(get_db()) as session:
        jalankan_tugas_scraping(session=session)

@router.post("/scraping/run", status_code=202)
async def run_scraping(
    background_tasks: BackgroundTasks,
):
    """Triggers a scraping process in the background for all targets."""
    background_tasks.add_task(_run_manual_scraping)

    return {
        "message": "Scraping process for all targets started in the background.",
    }

# === Scheduled Scraping ===

class ScheduleRequest(BaseModel):
    """Defines the expected request body for creating a schedule."""
    interval: str # e.g., "daily", "weekly", "monthly"

# Mapping from frontend interval values to APScheduler arguments
INTERVAL_MAP: Dict[str, Dict[str, int]] = {
    "daily": {"days": 1},
    "weekly": {"weeks": 1},
    "monthly": {"days": 30},
    "semester": {"days": 180},
}

JOB_ID = "scheduled_scraping_job"

def _run_scheduled_scraping(**kwargs):
    """Wrapper function to run scraping job with its own database session."""
    print("Running scheduled scraping job...")
    with next(get_db()) as session:
        jalankan_tugas_scraping(session=session)
    print("Scheduled scraping job finished.")

@router.post("/scraping/schedule", status_code=201)
async def create_schedule(request: ScheduleRequest):
    """Creates or updates the automated scraping schedule."""
    if request.interval not in INTERVAL_MAP:
        raise HTTPException(status_code=400, detail="Invalid interval specified.")

    trigger_args = INTERVAL_MAP[request.interval]

    try:
        scheduler.add_job(
            _run_scheduled_scraping,
            trigger='interval',
            id=JOB_ID,
            replace_existing=True,
            kwargs={"interval": request.interval},  # Store interval name in job metadata
            **trigger_args
        )
        job = scheduler.get_job(JOB_ID)
        return {
            "message": f"Scraping schedule updated to run every {request.interval}.",
            "job_id": job.id,
            "next_run": job.next_run_time,
            "interval": request.interval
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to schedule job: {e}")

@router.get("/scraping/schedule")
async def get_schedule():
    """Retrieves the details of the current scraping schedule."""
    job = scheduler.get_job(JOB_ID)
    if not job:
        return {"interval": None, "next_run": None}

    # Retrieve the interval name directly from the job's kwargs
    interval_str = job.kwargs.get('interval')
    
    return {
        "job_id": job.id,
        "next_run": job.next_run_time,
        "interval": interval_str
    }

@router.delete("/scraping/schedule", status_code=200)
async def delete_schedule():
    """Deletes the automated scraping schedule."""
    try:
        scheduler.remove_job(JOB_ID)
        return {"message": "Scraping schedule has been removed."}
    except Exception as e:
        # APScheduler raises an exception if the job doesn't exist
        raise HTTPException(status_code=404, detail="No scheduled job found to delete.")
