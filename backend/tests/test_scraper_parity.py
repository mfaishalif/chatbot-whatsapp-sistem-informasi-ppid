import logging
import sys
import json
from unittest.mock import patch
from app.rag.llm_scraper_service import scrape_with_llm

# Setup logging
logging.basicConfig(level=logging.INFO)

def test_parity():
    print("Testing LLM Scraper Parity (Laporan Keuangan Logic)...")
    
    # Mock HTML that mimics the target page structure
    mock_html = """
    <html>
        <body>
            <div id="content">
                <h1>Laporan Keuangan Daerah</h1>
                <p>Berikut adalah laporan keuangan yang dapat diunduh:</p>
                
                <p>Laporan Keuangan Tahun 2024 - <a href="http://ppid.bojonegorokab.go.id/doc/lap2024.pdf">Download Disini</a></p>
                <p>Laporan Realisasi Anggaran 2023 - <a href="http://ppid.bojonegorokab.go.id/doc/lra2023.pdf">Unduh</a></p>
                <p>Neraca Daerah 2022 <a href="http://ppid.bojonegorokab.go.id/doc/neraca2022.pdf">Klik Disini</a></p>
            </div>
        </body>
    </html>
    """
    
    # Define Schema to replicate specialized scraper logic
    # Specialized scraper extracts: judul (clean), tahun, url
    schema = {
        "reports": [
            {
                "title": "str (The document title, remove words like 'Download', 'Unduh')",
                "year": "int (The year found in the title)",
                "url": "str (The full href link)"
            }
        ]
    }
    
    # We patch fetch_html to return our mock, but we let the REAL LLM run
    with patch('app.rag.llm_scraper_service.fetch_html', return_value=mock_html):
        print("\n--- Running LLM Scraper with Schema ---")
        result = scrape_with_llm("http://mock-url.com", schema=schema)
        
        if result and "structured_data" in result:
            data = result["structured_data"]
            print(f"LLM Output:\n{json.dumps(data, indent=2)}")
            
            reports = data.get("reports", [])
            if len(reports) == 3:
                print("SUCCESS: Extracted 3 reports.")
                
                # Check first item
                r1 = reports[0]
                if "2024" in str(r1.get("year")) and "lap2024.pdf" in r1.get("url"):
                    print("SUCCESS: Report 1 details correct.")
                else:
                    print(f"FAILURE: Report 1 details incorrect: {r1}")
                    
                # Check cleaning logic (LLM should be smart enough to remove 'Download Disini')
                if "Download" not in r1.get("title"):
                    print("SUCCESS: Title cleaned (mostly).")
                else:
                    print(f"WARNING: Title might contain noise: {r1.get('title')}")
            else:
                print(f"FAILURE: Expected 3 reports, got {len(reports)}")
        else:
            print("FAILURE: No structured data returned (LLM might have failed or format error).")

if __name__ == "__main__":
    test_parity()
