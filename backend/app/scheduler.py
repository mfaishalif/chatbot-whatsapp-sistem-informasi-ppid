from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from app.db.database import engine

# Configure the job store
jobstores = {
    'default': SQLAlchemyJobStore(engine=engine)
}

# Initialize the scheduler with the configured job store
scheduler = AsyncIOScheduler(jobstores=jobstores)
