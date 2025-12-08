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
TARGET_URL = "https://ppid.bojonegorokab.go.id/alur-informasi/"
OUTPUT_FILE = "dataset_alur_informasi_ai.jsonl"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_ollama_diagram_analysis(image_bytes):
    """
    Mengirim gambar ke Ollama Local (Qwen2.5-VL) dengan prompt khusus
    untuk membaca DIAGRAM ALIR / FLOWCHART.
    """
    print(f"      ...Mengirim diagram ke Ollama ({OLLAMA_MODEL}) untuk dianalisa...")
    try:
        # --- PROMPT KHUSUS DIAGRAM ---
        prompt = """
        Peran: Kamu adalah analis sistem yang ahli membaca diagram alur (flowchart).
        Tugas: Analisa gambar diagram "Alur Informasi" ini.
        
        Instruksi Penting:
        1. JANGAN gunakan kata pengantar basa-basi. Langsung jelaskan isinya.
        2. Baca semua teks yang ada di dalam kotak, lingkaran, atau di dekat panah.
        3. Jelaskan langkah-langkah alurnya secara berurutan (kronologis) dari awal sampai akhir.
        4. Gunakan format poin-poin (bullet points) agar mudah dibaca.
        
        Contoh output yang diharapkan:
        - Langkah 1: Pemohon mengajukan permohonan ke Desk Layanan.
        - Langkah 2: Petugas memverifikasi berkas. Jika tidak lengkap, dikembalikan ke Pemohon.
        - Langkah 3: Jika lengkap, diproses oleh PPID...
        
        Jawab dalam Bahasa Indonesia formal.
        """
        
        # Mengirim request ke Ollama
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[image_bytes]
        )
        
        text_result = response['response'].strip()
        
        # Pembersihan regex jaga-jaga jika AI masih basa-basi
        clean_result = re.sub(r'^(Baik|Berikut|Analisis).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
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

def scrape_alur_informasi(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # Ambil Judul Halaman sebagai konteks
    h1_tag = content_div.find('h1')
    page_title = (h1_tag.get_text(strip=True) if h1_tag else "") or "Alur Informasi PPID"
    
    print(f"[*] Memindai halaman: {page_title}...")
    
    # Cari gambar utama konten. 
    # Di struktur ini, gambar ada di dalam <p><a><img></a></p>
    # Kita cari semua img di dalam content div
    images = content_div.find_all('img')
    
    processed_urls = set()

    for img in images:
        src = img.get('src')
        if not src or src in processed_urls: continue
        
        # Filter: Hanya ambil gambar yang relevan. 
        # Ciri gambar konten utama biasanya punya class 'wp-image-...' atau ukurannya besar.
        # Kita skip jika itu icon/logo kecil.
        if "logo" in src.lower() or "icon" in src.lower(): continue
        if not src.startswith('http'): continue

        print(f"   -> Menemukan gambar diagram: {src.split('/')[-1]}")
        
        # Download Gambar
        try:
            img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=30)
            if img_resp.status_code == 200:
                # Analisa AI Khusus Diagram
                ai_desc = get_ollama_diagram_analysis(img_resp.content)
                
                item = {
                    "kategori": "Diagram Alur / Infografis",
                    "judul": page_title,
                    "url_gambar": src,
                    # Hasil analisis AI yang terstruktur
                    "deskripsi_alur": ai_desc,
                    # Teks gabungan untuk RAG
                    "rag_text": f"Informasi tentang {page_title}. Berikut adalah penjelasan langkah-langkahnya berdasarkan diagram: {ai_desc}"
                }
                
                extracted_data.append(item)
                processed_urls.add(src)
                print("      [AI Selesai] Analisis diagram berhasil didapatkan.")
                
                # Jeda sebentar
                time.sleep(2)
                
        except Exception as e:
            print(f"      [!] Gagal memproses gambar: {e}")
            
    if not extracted_data:
        print("   [!] Tidak ada gambar diagram yang ditemukan di halaman ini.")

    return extracted_data

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] Data diagram tersimpan di '{OUTPUT_FILE}'")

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
        return scrape_alur_informasi(html)
    return []

# --- EXECUTION ---
html_snippet = """
<div id="content">
    <h1>Alur Informasi</h1>
    <p>&nbsp;</p>
    <p>
        <a href="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/09/Alur-Informasi-PPID.png">
            <img class="alignnone wp-image-6746 size-full" src="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/09/Alur-Informasi-PPID.png" alt="" width="4000" height="3000">
        </a>
    </p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_alur_informasi(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode dengan snippet
        print("--- Demo Mode ---")
        results = scrape_alur_informasi(html_snippet)
        save_to_jsonl(results)
