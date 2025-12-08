import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Reuse env loading logic
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

ws_env = PROJECT_ROOT / "whatsapp_service" / ".env.local"
if ws_env.exists():
    load_dotenv(ws_env)

DATABASE_URL = os.getenv("DATABASE_URL")
if "@db:" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("@db:", "@localhost:")

engine = create_engine(DATABASE_URL)

sql = text("""
SELECT proname, pg_get_function_arguments(oid) 
FROM pg_proc 
WHERE pronamespace = (SELECT oid FROM pg_namespace WHERE nspname = 'ai')
AND proname LIKE '%ollama%';
""")

print("--- Inspecting 'ai' schema functions (ollama related) ---")
with engine.connect() as conn:
    rows = conn.execute(sql).fetchall()
    for row in rows:
        print(f"Function: {row[0]}")
        print(f"Arguments: {row[1]}")
        print("-" * 20)
