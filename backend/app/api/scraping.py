from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

from sqlmodel import Session
from app.db.database import get_db
from app.rag.scraper_service import jalankan_tugas_scraping
from app.scheduler import scheduler

router = APIRouter()

# === Manual Scraping ===

class ScrapeRequest(BaseModel):
    """Defines the expected request body for starting a manual scrape job."""
    categories: List[str]

@router.post("/scraping/run", status_code=202)
async def run_scraping(
    request: ScrapeRequest, 
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_db) # Inject database session
):
    """Triggers a scraping process in the background for the specified categories."""
    categories_to_run = request.categories
    if not categories_to_run:
        return {"message": "No categories specified. Nothing to do."}

    background_tasks.add_task(
        jalankan_tugas_scraping, 
        kategori_list=categories_to_run,
        session=session # Pass the session to the scraper service
    )

    return {
        "message": "Scraping process started in the background.",
        "categories": categories_to_run
    }

# === Scheduled Scraping ===

class ScheduleRequest(BaseModel):
    """Defines the expected request body for creating a schedule."""
    interval: str # e.g., "daily", "weekly", "monthly"

# Mapping from frontend interval values to APScheduler arguments
INTERVAL_MAP: Dict[str, Dict[str, int]] = {
    "daily": {"days": 1},
    "weekly": {"weeks": 1},
    "monthly": {"months": 1},
    "semester": {"months": 6},
}

JOB_ID = "scheduled_scraping_job"

def _run_scheduled_scraping():
    """Wrapper function to run scraping job with its own database session."""
    print("Running scheduled scraping job...")
    with next(get_db()) as session:
        jalankan_tugas_scraping(kategori_list=['all'], session=session)
    print("Scheduled scraping job finished.")

@router.post("/scraping/schedule", status_code=201)
async def create_schedule(request: ScheduleRequest):
    """Creates or updates the automated scraping schedule."""
    if request.interval not in INTERVAL_MAP:
        raise HTTPException(status_code=400, detail="Invalid interval specified.")

    trigger_args = INTERVAL_MAP[request.interval]

    try:
        scheduler.add_job(
            _run_scheduled_scraping, # Use the wrapper function
            trigger='interval',
            id=JOB_ID,
            replace_existing=True,
            **trigger_args
        )
        job = scheduler.get_job(JOB_ID)
        return {
            "message": f"Scraping schedule updated to run every {request.interval}.",
            "job_id": job.id,
            "next_run": job.next_run_time
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to schedule job: {e}")

@router.get("/scraping/schedule")
async def get_schedule():
    """Retrieves the details of the current scraping schedule."""
    job = scheduler.get_job(JOB_ID)
    if not job:
        return {"message": "No scraping job is currently scheduled."}
    
    return {
        "job_id": job.id,
        "next_run": job.next_run_time,
        "interval": str(job.trigger)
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
