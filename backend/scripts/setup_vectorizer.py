import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Robust Env Loading
SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

print(f"DEBUG: Script looking for env files in {PROJECT_ROOT}")

# Add backend to sys.path to allow imports
sys.path.append(str(BACKEND_DIR))

# Priority 1: whatsapp_service/.env.local (Contains localhost settings for local dev)
ws_env = PROJECT_ROOT / "whatsapp_service" / ".env.local"
if ws_env.exists():
    print(f"Loading env from: {ws_env}")
    load_dotenv(ws_env)

# Priority 2: scraper_service/.env.local
ss_env = PROJECT_ROOT / "scraper_service" / ".env.local"
if ss_env.exists() and not os.getenv("DATABASE_URL"):
    print(f"Loading env from: {ss_env}")
    load_dotenv(ss_env)

# Priority 3: Root .env.prod
prod_env = PROJECT_ROOT / ".env.prod"
if prod_env.exists() and not os.getenv("DATABASE_URL"):
    print(f"Loading env from: {prod_env}")
    load_dotenv(prod_env)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("Error: DATABASE_URL not found in any .env files.")
    sys.exit(1)

# Fix for Docker hostname if running locally
if "@db:" in DATABASE_URL:
    print("Detected 'db' hostname in DATABASE_URL. Replacing with 'localhost' for local script execution...")
    DATABASE_URL = DATABASE_URL.replace("@db:", "@localhost:")

# Ensure we connect as admin/postgres to convert to pgai
engine = create_engine(DATABASE_URL)

OLLAMA_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
VECTOR_DIM = int(os.getenv("OLLAMA_EMBEDDING_DIMENSION", 768))

# Import Models to Ensure Tables Exist
from sqlmodel import SQLModel
# Import the tables specifically (this registers them in SQLModel.metadata)
from app.models.content_items import ContentItem, TextContent, ImageContent, DocumentContent, ScrapingLog

def setup_vectorizer():
    print(f"Setting up Vectorizer for model: {OLLAMA_MODEL} ({VECTOR_DIM} dims)")
    print(f"Target DB: {DATABASE_URL.split('@')[-1]}") 
    
    # 1. Ensure Tables Exist
    print("Checking/Creating tables...")
    SQLModel.metadata.create_all(engine)
    print("✅ Tables verified/created.")

    # 2. Setup Vectorizer
    connector_url = "http://ollama:11434" # Docker internal URL
    
    tables = [
        "text_content",
        "image_content",
        "document_content"
    ]
    
        
    # Enable pgai extension globally first
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS ai CASCADE;"))
        conn.commit()

    for table in tables:
        print(f"Processing vectorizer for: {table}...")
        
        # Configure the vectorizer
        sql = text(f"""
            SELECT ai.create_vectorizer(
                '{table}'::regclass,
                embedding => ai.embedding_ollama(
                    model => '{OLLAMA_MODEL}',
                    dimensions => {VECTOR_DIM}
                ),
                chunking => ai.chunking_recursive_character_text_splitter(
                    'formatted_rag_text',
                    chunk_size => 1024,
                    chunk_overlap => 100
                ),
                formatting => ai.formatting_python_template('$chunk') 
            );
        """)
        
        try:
            with engine.connect() as conn:
                conn.execute(sql)
                conn.commit()
            print(f"✅ Vectorizer registered for {table}")
        except Exception as e:
            print(f"⚠️  Note for {table}: {e}")

if __name__ == "__main__":
    setup_vectorizer()
