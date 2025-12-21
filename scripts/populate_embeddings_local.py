#!/usr/bin/env python3
"""
Populate Embeddings Script (Local Version)
==========================================
Script to backfill missing embeddings in the database using the local Ollama instance.
This bypasses the internal Docker networking issues by running on the host.

Usage:
    python scripts/populate_embeddings_local.py
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from ollama import Client
import time

# Configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "ppid"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "password"),
}

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "bge-m3:latest")

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        return None

def generate_embedding(client, text):
    try:
        # Truncate text if too long (approx 8000 chars is safe limit for many models, 
        # but bge-m3 can handle large context. Being safe with 2000 chars for now)
        if len(text) > 4000:
            text = text[:4000]
            
        response = client.embeddings(model=EMBEDDING_MODEL, prompt=text)
        return response.get("embedding", [])
    except Exception as e:
        print(f"   ⚠️  Error generating embedding: {e}")
        return []

def process_table(table_name, text_columns, id_column="id"):
    print(f"\nProcessing table: {table_name}")
    conn = get_db_connection()
    if not conn:
        return

    client = Client(host=OLLAMA_HOST)
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Check how many need processing
            cur.execute(f"SELECT count(*) as count FROM {table_name} WHERE embedding IS NULL")
            result = cur.fetchone()
            count = result['count']
            
            print(f"   Found {count} rows waiting for embeddings.")
            if count == 0:
                print("   Nothing to do.")
                return

            # Fetch items
            # Select ID and text columns
            cols = ", ".join([id_column] + text_columns)
            cur.execute(f"SELECT {cols} FROM {table_name} WHERE embedding IS NULL")
            rows = cur.fetchall()
            
            processed = 0
            for row in rows:
                item_id = row[id_column]
                
                # Combine text columns
                text_parts = []
                for col in text_columns:
                    val = row.get(col)
                    if val:
                        text_parts.append(str(val))
                
                full_text = "\n".join(text_parts)
                
                if not full_text.strip():
                    print(f"   ⚠️  Skipping ID {item_id}: Empty text content")
                    continue
                
                # Generate embedding
                print(f"   Generating embedding for ID {item_id}...", end="", flush=True)
                embedding = generate_embedding(client, full_text)
                
                if embedding:
                    # Update DB
                    embedding_str = "[" + ",".join(map(str, embedding)) + "]"
                    update_sql = f"UPDATE {table_name} SET embedding = %s::vector WHERE {id_column} = %s"
                    
                    with conn.cursor() as write_cur:
                        write_cur.execute(update_sql, (embedding_str, item_id))
                        conn.commit()
                    print(" Done.")
                    processed += 1
                else:
                    print(" Failed.")
                
                # Rate limiting just in case
                # time.sleep(0.1)
                
            print(f"   ✅ Finished processing {table_name}. Updated {processed}/{count} rows.")
            
    except Exception as e:
        print(f"❌ Error processing {table_name}: {e}")
    finally:
        conn.close()

def main():
    print("="*50)
    print("🤖 POPULATING EMBEDDINGS (LOCAL)")
    print(f"Model: {EMBEDDING_MODEL}")
    print("="*50)
    
    # 1. Process text_content
    # Columns to embed: usually just 'content' is enough, but 'title' is good context
    process_table("text_content", ["title", "content"])
    
    # 2. Process document_content
    process_table("document_content", ["title", "description"])
    
    print("\n🎉 All done!")

if __name__ == "__main__":
    main()
