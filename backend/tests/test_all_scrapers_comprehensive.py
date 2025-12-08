import sys
import os
import time
from sqlmodel import Session
from app.rag.scraper_service import jalankan_scrape_khusus
from app.rag.specialized_scrapers import SCRAPER_MAPPING
from app.db.database import engine

# List of all scrapers and their target URLs
# Based on the analysis of individual scraper files
SCRAPER_TARGETS = {
    "standar-layanan": "https://ppid.bojonegorokab.go.id/standar-layanan/",
    "alur-informasi": "https://ppid.bojonegorokab.go.id/alur-informasi/",
    "maklumat-pelayanan": "https://ppid.bojonegorokab.go.id/maklumat-pelayanan/",
    "alur-keberatan": "https://ppid.bojonegorokab.go.id/alur-keberatan/",
    "survei-kepuasan-masyarakat": "https://ppid.bojonegorokab.go.id/survei-kepuasan-masyarakat/",
    "desk-layanan": "https://ppid.bojonegorokab.go.id/desk-layanan/",
    "data-pemohon-informasi": "https://ppid.bojonegorokab.go.id/data-pemohon-informasi/",
    "aset-ppid": "https://ppid.bojonegorokab.go.id/aset-ppid/",
    "laporan-keuangan": "https://ppid.bojonegorokab.go.id/laporan-keuangan/",
    "dip-bojonegoro": "https://ppid.bojonegorokab.go.id/dip-bojonegoro/",
    "laporan/": "https://ppid.bojonegorokab.go.id/laporan/",
    "layanan-perizinan": "https://ppid.bojonegorokab.go.id/layanan-perizinan/",
    "laporan-harta-kekayaan-pejabat": "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/",
    "panduan-layanan-ppid": "https://ppid.bojonegorokab.go.id/panduan-layanan-ppid/",
    "regulasi": "https://ppid.bojonegorokab.go.id/regulasi/",
    "rencana-umum-pengadaan-rup": "https://ppid.bojonegorokab.go.id/rencana-umum-pengadaan-rup/",
    "sk-ppid": "https://ppid.bojonegorokab.go.id/sk-ppid-2025/",
    "transparansi-anggaran": "https://ppid.bojonegorokab.go.id/transparansi-anggaran/"
}

def test_all_scrapers():
    print(f"\n{'='*60}")
    print(f"STARTING COMPREHENSIVE TEST FOR {len(SCRAPER_TARGETS)} SCRAPERS")
    print(f"{'='*60}\n")
    
    success_count = 0
    fail_count = 0
    results_summary = []

    with Session(engine) as session:
        for key, url in SCRAPER_TARGETS.items():
            print(f"\n>>> Testing Scraper: {key}")
            print(f"    Target URL: {url}")
            
            # Verify mapping exists
            if key not in SCRAPER_MAPPING:
                print(f"    [ERROR] Key '{key}' NOT FOUND in specialized_scrapers.py mapping!")
                fail_count += 1
                results_summary.append((key, "MAPPING ERROR", 0))
                continue
                
            print(f"    Mapped File: {SCRAPER_MAPPING[key]}")
            
            try:
                start_time = time.time()
                # Execute Scraper
                count = jalankan_scrape_khusus(url, session)
                duration = time.time() - start_time
                
                if count is not None:
                    print(f"    [SUCCESS] Processed {count} items in {duration:.2f}s")
                    success_count += 1
                    results_summary.append((key, "SUCCESS", count))
                else:
                    print(f"    [WARNING] Scraper returned None (possibly no data found or error handled internally)")
                    # We count this as success if it didn't crash, but note it
                    success_count += 1 
                    results_summary.append((key, "SUCCESS (No Data)", 0))
                    
            except Exception as e:
                print(f"    [FAILURE] Exception occurred: {str(e)}")
                fail_count += 1
                results_summary.append((key, f"FAILED: {str(e)}", 0))
            
            # Small delay between scrapers to be polite
            time.sleep(1)

    print(f"\n{'='*60}")
    print(f"TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Total Scrapers: {len(SCRAPER_TARGETS)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {fail_count}")
    print("-" * 60)
    print(f"{'KEY':<35} | {'STATUS':<20} | {'ITEMS'}")
    print("-" * 60)
    for key, status, count in results_summary:
        print(f"{key:<35} | {status:<20} | {count}")
    print("-" * 60)

if __name__ == "__main__":
    test_all_scrapers()
