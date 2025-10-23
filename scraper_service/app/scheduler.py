"""
File: backend/app/scheduler.py
Deskripsi: Konfigurasi dan inisialisasi APScheduler untuk tugas latar belakang.
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from app.db.database import engine

# Konfigurasi job store
jobstores = {
    'default': SQLAlchemyJobStore(engine=engine)
}

# Inisialisasi scheduler dengan job store yang dikonfigurasi
scheduler = AsyncIOScheduler(jobstores=jobstores)
