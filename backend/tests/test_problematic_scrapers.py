import sys
import os
import time
from sqlmodel import Session
from app.rag.scraper_service import jalankan_scrape_khusus
from app.rag.specialized_scrapers import SCRAPER_MAPPING
from app.db.database import engine

# List of problematic scrapers to test
PROBLEMATIC_TARGETS = {
    "standar-layanan": "https://ppid.bojonegorokab.go.id/standar-layanan/",
    "dip-bojonegoro": "https://ppid.bojonegorokab.go.id/dip-bojonegoro/"
}

def test_problematic_scrapers():
    print(f"\n{'='*60}")
    print(f"STARTING FOCUSED TEST FOR {len(PROBLEMATIC_TARGETS)} PROBLEMATIC SCRAPERS")
    print(f"{'='*60}\n")
    
    for key, url in PROBLEMATIC_TARGETS.items():
        print(f"\n>>> Testing Scraper: {key}")
        print(f"    Target URL: {url}")
        
        if key not in SCRAPER_MAPPING:
            print(f"    [ERROR] Key '{key}' NOT FOUND in specialized_scrapers.py mapping!")
            continue
            
        print(f"    Mapped File: {SCRAPER_MAPPING[key]}")
        
        try:
            start_time = time.time()
            # Execute Scraper
            with Session(engine) as session:
                count = jalankan_scrape_khusus(url, session)
            duration = time.time() - start_time
            
            if count is not None:
                print(f"    [SUCCESS] Processed {count} items in {duration:.2f}s")
            else:
                print(f"    [WARNING] Scraper returned None")
                
        except Exception as e:
            print(f"    [FAILURE] Exception occurred: {str(e)}")
            import traceback
            traceback.print_exc()
        
        print("-" * 60)

if __name__ == "__main__":
    test_problematic_scrapers()
