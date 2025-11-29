from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .api import whatsapp, scraping, auth, permohonan, informasi, chatbot
from .scheduler import scheduler
from .db.database import get_db
from .crud.user import get_user_by_username, create_user
from .schemas.user import UserCreate

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...")
    
    # Create initial admin user if not exists
    with next(get_db()) as session:
        admin_user = get_user_by_username(session, username="admin")
        if not admin_user:
            print("Admin user not found, creating one...")
            user_in = UserCreate(username="admin", password="password")
            create_user(session, user_in=user_in)
            print("Admin user created.")

        # Seed specialized scraper targets
        from .models.scraping import ScrapingTarget
        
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
                print(f"Seeding specialized target: {url}")
                new_target = ScrapingTarget(url=url, type="khusus")
                session.add(new_target)
        session.commit()

    # Start the scheduler
    scheduler.start()
    print("Scheduler has been started.")
    yield
    # Shutdown the scheduler
    print("Shutting down...")
    scheduler.shutdown()
    print("Scheduler has been shut down.")

app = FastAPI(title="WhatsApp Chatbot", lifespan=lifespan)

# Set up CORS
origins = [
    "http://localhost:5173", # Frontend origin
    "http://localhost:5174", # Frontend origin (fallback port)
    "http://localhost",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(whatsapp.router, prefix="/api")
app.include_router(scraping.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(permohonan.router, prefix="/api")
app.include_router(informasi.router, prefix="/api")
app.include_router(chatbot.router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Backend is running"}
