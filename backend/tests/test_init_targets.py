import sys
import os
from sqlmodel import Session, select

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.database import engine
from app.rag.scraper_service import initialize_scraping_targets, HARDCODED_TARGETS
from app.models.scraping import ScrapingTarget

def test_initialization():
    print("Testing initialization of hardcoded targets...")
    
    with Session(engine) as session:
        # Run initialization
        initialize_scraping_targets(session)
        
        # Verify targets in DB
        print("\nVerifying targets in database:")
        all_targets = session.exec(select(ScrapingTarget)).all()
        db_urls = {t.url for t in all_targets}
        
        missing_count = 0
        for target in HARDCODED_TARGETS:
            if target["url"] in db_urls:
                print(f"  [OK] Found: {target['url']}")
            else:
                print(f"  [MISSING] {target['url']}")
                missing_count += 1
        
        if missing_count == 0:
            print(f"\nSUCCESS: All {len(HARDCODED_TARGETS)} hardcoded targets are present in the database.")
        else:
            print(f"\nFAILURE: {missing_count} targets are missing.")

if __name__ == "__main__":
    test_initialization()
