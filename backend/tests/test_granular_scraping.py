import sys
import os
from sqlmodel import Session, select

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.database import engine
from app.rag.scraper_service import jalankan_tugas_scraping
from app.models.scraping import ScrapingTarget

def test_granular_scraping():
    print("Testing granular scraping execution...")
    
    with Session(engine) as session:
        # Get all targets
        targets = session.exec(select(ScrapingTarget)).all()
        if not targets:
            print("No targets found in database.")
            return

        # Pick the first 2 targets
        selected_targets = targets[:2]
        selected_ids = [t.id for t in selected_targets]
        
        print(f"\nSelected targets for testing: {[t.url for t in selected_targets]}")
        print(f"IDs: {selected_ids}")
        
        # Run scraping for selected IDs
        print("\nRunning scraping for selected IDs...")
        jalankan_tugas_scraping(session, target_ids=selected_ids)
        
        print("\nTest finished. Check logs above to verify only selected targets were processed.")

if __name__ == "__main__":
    test_granular_scraping()
