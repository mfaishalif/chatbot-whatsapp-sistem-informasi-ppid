"""
File: backend/app/main.py
Deskripsi: Titik masuk utama untuk aplikasi FastAPI.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .api import auth, permohonan, informasi, dashboard
from .db.database import get_db
from .crud.user import get_user_by_username, create_user
from .schemas.user import UserCreate


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Fungsi lifespan untuk menangani startup dan shutdown aplikasi.
    """
    print("Memulai aplikasi Backend Admin...")
    
    # Buat pengguna admin awal jika belum ada
    with next(get_db()) as session:
        admin_user = get_user_by_username(session, username="admin")
        if not admin_user:
            print("Pengguna admin tidak ditemukan, membuat baru...")
            user_in = UserCreate(username="admin", password="password")
            create_user(session, user_in=user_in)
            print("Pengguna admin berhasil dibuat.")

    # Scheduler dipindahkan ke service terpisah
    yield
    print("Mematikan aplikasi Backend Admin...")

app = FastAPI(title="Admin Dashboard Backend", lifespan=lifespan)

# Konfigurasi CORS
origins = [
    "http://localhost:5173", # Origin Frontend
    "http://localhost:5174", # Origin Frontend (port cadangan)
    "http://localhost",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(permohonan.router, prefix="/api")
app.include_router(informasi.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")

@app.get("/")
def read_root():
    """Endpoint root untuk pemeriksaan kesehatan."""
    return {"message": "Backend berjalan"}
