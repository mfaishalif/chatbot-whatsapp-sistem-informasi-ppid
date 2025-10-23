from fastapi import FastAPI
from contextlib import asynccontextmanager
from .api import scraping
from .scheduler import scheduler
from .db.database import get_db
from .models.scraping import ScrapingTarget

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Memulai Scraper Service...")
    
    # Initialize basic targets if needed
    with next(get_db()) as session:
        # Seed target scraper khusus
        specialized_targets = [
            "https://ppid.bojonegorokab.go.id/standar-layanan/",
            "https://ppid.bojonegorokab.go.id/alur-informasi/",
            "https://ppid.bojonegorokab.go.id/maklumat-pelayanan/",
            "https://ppid.bojonegorokab.go.id/alur-keberatan/",
            "https://ppid.bojonegorokab.go.id/survei-kepuasan-masyarakat/",
            "https://ppid.bojonegorokab.go.id/desk-layanan/",
        ]

        for url in specialized_targets:
            existing_target = session.query(ScrapingTarget).filter(ScrapingTarget.url == url).first()
            if not existing_target:
                print(f"Seeding target khusus: {url}")
                new_target = ScrapingTarget(url=url, type="khusus")
                session.add(new_target)
        session.commit()
    
    scheduler.start()
    print("Scheduler telah dimulai.")
    yield
    print("Mematikan Scraper Service...")
    scheduler.shutdown()
    print("Scheduler telah dimatikan.")

app = FastAPI(title="Scraper Service", lifespan=lifespan)

app.include_router(scraping.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "service": "Scraper Service",
        "status": "running",
        "version": "1.0.0"
    }
