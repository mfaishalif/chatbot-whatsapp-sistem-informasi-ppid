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
TARGET_URL = "https://ppid.bojonegorokab.go.id/alur-keberatan/"
OUTPUT_FILE = "dataset_alur_keberatan_ai.jsonl"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_ollama_diagram_analysis(image_bytes):
    """
    Mengirim gambar ke Ollama Local (Qwen2.5-VL) dengan prompt khusus
    untuk membaca DIAGRAM ALUR KEBERATAN.
    """
    print(f"      ...Mengirim diagram ke Ollama ({OLLAMA_MODEL}) untuk dianalisa...")
    try:
        # --- PROMPT KHUSUS ---
        prompt = """
        Peran: Kamu adalah analis standar operasional prosedur (SOP).
        Tugas: Analisa gambar diagram "Alur Keberatan Informasi" ini.
        
        Instruksi:
        1. Identifikasi pihak-pihak yang terlibat (misal: Pemohon, Petugas, Atasan PPID).
        2. Jelaskan urutan langkahnya dari awal (pengajuan keberatan) sampai akhir (tanggapan/keputusan).
        3. Perhatikan detail seperti "Batas Waktu" (misal: 30 hari kerja) jika tertulis di diagram.
        4. Tuliskan dalam bentuk daftar langkah berurutan (bullet points).
        
        Hindari basa-basi pembuka. Langsung ke hasil analisa.
        """
        
        # Mengirim request ke Ollama
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[image_bytes]
        )
        
        text_result = response['response'].strip()
        
        # Pembersihan regex (safety net)
        clean_result = re.sub(r'^(Baik|Berikut|Analisis|Berdasarkan).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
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

def scrape_alur_keberatan(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # Ambil Judul Halaman
    h1_tag = content_div.find('h1')
    page_title = (h1_tag.get_text(strip=True) if h1_tag else "") or "Alur Keberatan Informasi"
    
    print(f"[*] Memindai halaman: {page_title}...")
    
    # Cari gambar utama
    images = content_div.find_all('img')
    processed_urls = set()

    for img in images:
        src = img.get('src')
        if not src or src in processed_urls: continue
        
        # Filter gambar relevan
        if "logo" in src.lower() or "icon" in src.lower(): continue
        if not src.startswith('http'): continue

        print(f"   -> Menemukan gambar diagram: {src.split('/')[-1]}")
        
        try:
            # Download Gambar
            img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=30)
            if img_resp.status_code == 200:
                # Analisa AI
                ai_desc = get_ollama_diagram_analysis(img_resp.content)
                
                item = {
                    "kategori": "Diagram Alur / Infografis",
                    "judul": page_title,
                    "url_gambar": src,
                    "deskripsi_alur": ai_desc,
                    "rag_text": f"Informasi tentang {page_title}. Prosedur pengajuan keberatan adalah sebagai berikut: {ai_desc}"
                }
                
                extracted_data.append(item)
                processed_urls.add(src)
                print("      [AI Selesai] Analisis diagram berhasil.")
                
                time.sleep(2)
                
        except Exception as e:
            print(f"      [!] Gagal memproses gambar: {e}")
            
    if not extracted_data:
        print("   [!] Tidak ada gambar diagram yang ditemukan.")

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
        return scrape_alur_keberatan(html)
    return []

# --- EXECUTION ---
html_snippet = """
<div id="content">
    <h1>Alur Keberatan</h1>
    <p>
        <a href="..."><img src="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/09/Alur-Keberatan-PPID.png"></a>
    </p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_alur_keberatan(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = scrape_alur_keberatan(html_snippet)
        save_to_jsonl(results)
