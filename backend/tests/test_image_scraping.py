import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.rag.scraper_service import ekstrak_info_halaman_statis

def test_scraping():
    url = "https://ppid.bojonegorokab.go.id/profil-ppid/"
    print(f"Testing scraping for: {url}")
    
    result = ekstrak_info_halaman_statis(url)
    
    if result:
        print("\n--- Result ---")
        print(f"Title: {result['judul']}")
        print(f"Content Length: {len(result['konten'])}")
        print("--- Content Preview ---")
        print(result['konten'][:500])
        
        if "--- INFORMASI VISUAL ---" in result['konten']:
            print("\n[SUCCESS] Image descriptions found in content!")
        else:
            print("\n[WARNING] No image descriptions found (maybe no images on page or AI failed).")
    else:
        print("[FAILED] Scraping returned None")

if __name__ == "__main__":
    test_scraping()
