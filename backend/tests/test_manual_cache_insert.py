from sqlmodel import Session, text
from app.db.database import engine
import os

def test_manual_insert():
    print("Testing manual insert into semantic_cache...")
    db_ollama_host = os.getenv("OLLAMA_DB_HOST", "http://host.docker.internal:11434")
    
    insert_query = text(f"""
        INSERT INTO semantic_cache (query_text, response_text, embedding, created_at)
        VALUES (:query, :response, ai.ollama_embed('bge-m3:latest', :query, host => :host), :created_at)
    """)
    
    from datetime import datetime
    params = {
        "query": "Test Query Manual Fixed", 
        "response": "Test Response Manual Fixed", 
        "host": db_ollama_host,
        "created_at": datetime.utcnow()
    }
    
    try:
        with Session(engine) as session:
            session.exec(insert_query, params=params)
            session.commit()
            print("SUCCESS: Manual insert successful.")
    except Exception as e:
        print(f"ERROR: Manual insert failed: {e}")

if __name__ == "__main__":
    test_manual_insert()
