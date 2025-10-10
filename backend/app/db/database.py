"""
File: backend/app/db/database.py
Deskripsi: Konfigurasi koneksi database dan session generator.
"""
import os
from sqlmodel import create_engine, Session
from dotenv import load_dotenv

# Muat variabel lingkungan dari file .env
# Muat variabel lingkungan
# Prioritas: 1. System Environment (Docker/Shell) 2. .env.local 3. .env
# load_dotenv secara default TIDAK menimpa variabel yang sudah ada (override=False)
load_dotenv(dotenv_path=".env.local") 
load_dotenv() 

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("Variabel lingkungan DATABASE_URL tidak diatur")

engine = create_engine(DATABASE_URL, echo=False)

def get_db():
    """Generator dependensi database session."""
    with Session(engine) as session:
        yield session
