import sys
import os
from sqlmodel import Session
from app.rag.scraper_service import jalankan_scrape_khusus
from app.rag.specialized_scrapers import SCRAPER_MAPPING
from app.db.database import engine

# No need to manually create engine/sessionmaker as we import engine from app.db.database

def test_scraper(key, url):
    print(f"\n{'='*50}")
    print(f"Testing Scraper: {key}")
    print(f"Target URL: {url}")
    print(f"{'='*50}")
    
    print(f"Target URL: {url}")
    print(f"{'='*50}")
    
    try:
        # Check mapping
        if key not in SCRAPER_MAPPING:
            print(f"[!] Key '{key}' not found in SCRAPER_MAPPING.")
            return

        print(f"[*] Mapped to file: {SCRAPER_MAPPING[key]}")
        
        # Run Scraper
        with Session(engine) as session:
            count = jalankan_scrape_khusus(url, session)
            print(f"[*] Result: {count} items processed and saved to DB.")
        
    except Exception as e:
        print(f"[!] Error during test: {e}")

if __name__ == "__main__":
    # List of scrapers to test (Representative subset)
    # We choose 3 different types:
    # 1. Laporan Keuangan (Simple Text/Links) - We just fixed this
    # 2. SK PPID (PDF Downloads)
    # 3. Standar Layanan (Images/OCR)
    
    test_cases = [
        ("laporan-keuangan", "https://ppid.bojonegorokab.go.id/laporan-keuangan/"),
        ("sk-ppid", "https://ppid.bojonegorokab.go.id/sk-ppid-2025/"),
        ("standar-layanan", "https://ppid.bojonegorokab.go.id/standar-layanan/")
    ]
    
    print("Starting Test for Specialized Scrapers...")
    
    for key, url in test_cases:
        test_scraper(key, url)
        
    print("\n[Done] Test execution completed.")
