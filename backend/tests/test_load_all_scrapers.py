import sys
import os
from app.rag.specialized_scrapers import SCRAPER_MAPPING, load_scraper_module

def test_load_scrapers():
    print("Testing loading of all specialized scrapers...")
    success_count = 0
    fail_count = 0
    
    for key, filename in SCRAPER_MAPPING.items():
        print(f"Loading {filename} (Key: {key})...")
        module = load_scraper_module(filename)
        if module:
            if hasattr(module, 'scrape'):
                print(f"  [OK] Module loaded and has 'scrape' function.")
                success_count += 1
            else:
                print(f"  [FAIL] Module loaded but MISSING 'scrape' function.")
                fail_count += 1
        else:
            print(f"  [FAIL] Failed to load module.")
            fail_count += 1
            
    print(f"\nSummary: {success_count} loaded successfully, {fail_count} failed.")

if __name__ == "__main__":
    test_load_scrapers()
