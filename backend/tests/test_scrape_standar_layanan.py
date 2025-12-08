from app.db.database import get_db
from app.rag.scraper_service import jalankan_scrape_khusus

def test_scrape_standar_layanan():
    url = "https://ppid.bojonegorokab.go.id/standar-layanan/"
    print(f"Running scraper for: {url}")
    
    session_gen = get_db()
    session = next(session_gen)
    
    try:
        jalankan_scrape_khusus(url, session)
        print("Scraping completed.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    test_scrape_standar_layanan()
