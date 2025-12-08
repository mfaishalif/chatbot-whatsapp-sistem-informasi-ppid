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
TARGET_URL = "https://ppid.bojonegorokab.go.id/survei-kepuasan-masyarakat/"
OUTPUT_FILE = "dataset_survei_kepuasan_ai.jsonl"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_ollama_survey_analysis(image_bytes):
    print(f"      ...Mengirim gambar SKM ke Ollama ({OLLAMA_MODEL})...")
    try:
        # --- PROMPT KHUSUS INFOGRAFIS SKM ---
        prompt = """
        Peran: Kamu adalah Data Analyst Senior.
        Tugas: Ekstrak data kuantitatif dari infografis Hasil Survey Kepuasan Masyarakat (SKM) ini dengan presisi tinggi.

        Instruksi Ekstraksi:
        1. IDENTITAS: Catat Nama Dinas/Instansi dan Tahun survei.
        2. SKOR UTAMA: Ambil angka besar yang tertera, yaitu:
           - Nilai Konversi
           - Nilai Interval
           - Kategori / Mutu Pelayanan (Huruf dan Keterangan)
        3. DETAIL GRAFIK: Baca grafik batang dengan teliti. Sebutkan setiap 'Unsur Pelayanan' (seperti Persyaratan, Prosedur, Waktu, Biaya, dll) beserta 'Nilai Angka' desimal yang tertulis di atas batang tersebut.

        CONSTRAINT:
        - JANGAN gunakan kalimat pembuka (seperti "Berikut hasil analisis...").
        - Langsung berikan data dalam format list.
        """
        
        # Mengirim request ke Ollama
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[image_bytes]
        )
        
        text_result = response['response'].strip()
        
        # Pembersihan regex untuk menghapus basa-basi jika masih muncul
        clean_result = re.sub(r'^(Baik|Berikut|Analisis|Hasil).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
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

def scrape_survei_kepuasan(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # Ambil Judul Halaman
    h1_tag = content_div.find('h1')
    page_context = h1_tag.get_text(strip=True) if h1_tag else "Survei Kepuasan Masyarakat"
    
    print(f"[*] Memindai halaman: {page_context}...")
    
    # Cari semua gambar dalam konten
    images = content_div.find_all('img')
    processed_urls = set()

    for i, img in enumerate(images):
        src = img.get('src')
        if not src or src in processed_urls: continue
        
        # Filter gambar relevan (abaikan logo/icon kecil)
        if "logo" in src.lower() or "icon" in src.lower(): continue
        if not src.startswith('http'): continue

        print(f"   -> Menemukan gambar laporan #{i+1}: {src.split('/')[-1]}")
        
        try:
            # Download Gambar
            img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=30)
            if img_resp.status_code == 200:
                # Analisa AI
                ai_desc = get_ollama_survey_analysis(img_resp.content)
                
                # Coba ekstrak tahun/periode dari hasil AI untuk metadata
                # Cari 4 digit angka yang diawali 20 (misal 2024, 2025)
                tahun_match = re.search(r'(20\d{2})', ai_desc)
                tahun_estimasi = tahun_match.group(1) if tahun_match else "Tidak Diketahui"

                item = {
                    "kategori": "Hasil Survei SKM",
                    "tahun": tahun_estimasi,
                    "judul_gambar": f"Laporan SKM #{i+1}", # Judul sementara
                    "url_gambar": src,
                    "deskripsi_ai": ai_desc,
                    # Text untuk RAG: Menggabungkan hasil analisa AI sebagai konten utama
                    "rag_text": f"Data Survei Kepuasan Masyarakat (SKM) PPID Bojonegoro. Rincian Laporan: {ai_desc}"
                }
                
                extracted_data.append(item)
                processed_urls.add(src)
                print(f"      [AI Selesai] Data terekstrak (Tahun: {tahun_estimasi})")
                
                # Jeda sebentar
                time.sleep(2)
                
        except Exception as e:
            print(f"      [!] Gagal memproses gambar: {e}")

    return extracted_data

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] Data survei tersimpan di '{OUTPUT_FILE}'")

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
        return scrape_survei_kepuasan(html)
    return []

# --- EXECUTION ---
html_snippet = """
<div id="content">
    <h1>Survei Kepuasan Masyarakat</h1>
    <p><a href="..."><img src="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/09/WhatsApp-Image-2025-09-25-at-10.47.42_81c68ca9.jpg"></a></p>
    <p><a href="..."><img src="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/09/WhatsApp-Image-2025-09-25-at-10.47.42_40867adb.jpg"></a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_survei_kepuasan(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = scrape_survei_kepuasan(html_snippet)
        save_to_jsonl(results)
