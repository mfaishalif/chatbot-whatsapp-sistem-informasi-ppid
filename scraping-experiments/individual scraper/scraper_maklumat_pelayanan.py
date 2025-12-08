import requests
import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re
import os
import time
import ollama  # Import library Ollama
from PIL import Image
from io import BytesIO

# --- KONFIGURASI OLLAMA ---
OLLAMA_MODEL = "qwen2.5vl:3b"  # Nama model di Ollama Local

# --- Konfigurasi Scraper ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/maklumat-pelayanan/"
OUTPUT_FILE = "dataset_maklumat_pelayanan_ai.jsonl"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_ollama_maklumat_ocr(image_bytes):
    """
    Mengirim gambar Maklumat Pelayanan ke Ollama Local (Qwen2.5-VL)
    untuk melakukan OCR (Optical Character Recognition) teksnya.
    """
    print(f"      ...Mengirim gambar ke Ollama ({OLLAMA_MODEL}) untuk OCR...")
    try:
        # Prompt instruksi
        prompt = """
        Peran: Kamu adalah mesin OCR (Optical Character Recognition) presisi tinggi.
        Tugas: Baca dan tulis ulang SEMUA teks yang ada di dalam gambar ini apa adanya.
        
        Instruksi:
        1. Jangan tambahkan kata pengantar atau kesimpulan.
        2. Jaga format baris/paragraf agar mirip dengan aslinya.
        3. Pastikan tanda baca (kutip, koma, titik) tertulis dengan benar.
        """
        
        # Mengirim request ke Ollama
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[image_bytes]
        )
        
        text_result = response['response'].strip()
        
        # Pembersihan regex (safety net)
        clean_result = re.sub(r'^(Baik|Berikut|Teks).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
        return clean_result
    except Exception as e:
        return f"Gagal analisa AI Local: {str(e)}"

def fetch_page(url):
    try:
        response = requests.get(url, headers=HEADERS, verify=False, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"[!] Error request: {e}")
        return None

def scrape_maklumat_pelayanan(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # Ambil Judul Halaman
    h1_tag = content_div.find('h1')
    page_title = (h1_tag.get_text(strip=True) if h1_tag else "") or "Maklumat Pelayanan"
    
    print(f"[*] Memindai halaman: {page_title}...")
    
    # Cari gambar utama konten
    images = content_div.find_all('img')
    processed_urls = set()

    for img in images:
        src = img.get('src')
        if not src or src in processed_urls: continue
        
        # Filter gambar relevan
        if "logo" in src.lower() or "icon" in src.lower(): continue
        if not src.startswith('http'): continue

        print(f"   -> Menemukan gambar maklumat: {src.split('/')[-1]}")
        
        try:
            # Download Gambar
            img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=30)
            if img_resp.status_code == 200:
                # Analisa AI (OCR)
                ai_text = get_ollama_maklumat_ocr(img_resp.content)
                
                item = {
                    "kategori": "Maklumat Pelayanan",
                    "judul": page_title,
                    "url_gambar": src,
                    # Isi maklumat hasil OCR
                    "isi_maklumat": ai_text,
                    # Teks gabungan untuk RAG
                    "rag_text": f"Maklumat Pelayanan PPID Kabupaten Bojonegoro. Isi Maklumat: {ai_text}"
                }
                
                extracted_data.append(item)
                processed_urls.add(src)
                print("      [AI Selesai] OCR teks maklumat berhasil.")
                
                time.sleep(2)
                
        except Exception as e:
            print(f"      [!] Gagal memproses gambar: {e}")
            
    if not extracted_data:
        print("   [!] Tidak ada gambar maklumat yang ditemukan.")

    return extracted_data

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] Data tersimpan di '{OUTPUT_FILE}'")

# --- INTEGRATION INTERFACE ---
def scrape(url=None):
    """
    Fungsi utama untuk dipanggil oleh scraper_service.
    Mengembalikan list of dict (extracted data).
    """
    target_url = url if url else TARGET_URL
    print(f"[*] Starting scrape for: {target_url}")
    
    html = fetch_page(target_url)
    if html:
        return scrape_maklumat_pelayanan(html)
    return []

# --- EXECUTION ---
html_snippet = """
<div id="content">
    <h1>Maklumat Pelayanan</h1>
    <p>
        <a href="..."><img src="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/04/Baru-Maklumat-layanan-300x212.jpg"></a>
    </p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_maklumat_pelayanan(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = scrape_maklumat_pelayanan(html_snippet)
        save_to_jsonl(results)
