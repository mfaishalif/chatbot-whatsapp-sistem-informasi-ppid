import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re
import os
import time
from PIL import Image
from io import BytesIO
import ollama  # Import library Ollama

# --- Konfigurasi Scraper ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/desk-layanan/"
OUTPUT_FILE = "dataset_desk_layanan_ollama.jsonl"
OLLAMA_MODEL = "qwen2.5vl:3b"  # Nama model di Ollama Local

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_ollama_description(image_bytes):
    """Mengirim gambar ke Ollama Local (Qwen2.5-VL) untuk dideskripsikan"""
    print(f"      ...Mengirim gambar ke Ollama ({OLLAMA_MODEL})...")
    try:
        # Prompt instruksi
        prompt = """
        Peran: Kamu adalah mesin ekstraksi data otomatis (OCR & Scene Description).
        Tugas: Analisa gambar ini.
        
        Instruksi Penting:
        1. JANGAN gunakan kata pengantar seperti "Baik", "Tentu", "Berikut adalah", atau "Hasil analisis".
        2. LANGSUNG berikan poin-poin informasi.
        
        Isi Analisis:
        1. Jika foto ruangan: Deskripsikan fasilitas fisik (meja, kursi, alat bantu disabilitas).
        2. Jika foto dokumen/buku: Tulis ulang teks yang terbaca (OCR) apa adanya.
        3. Jika foto aksesibilitas: Jelaskan fungsinya.
        
        Jawab dalam Bahasa Indonesia formal.
        """

        # Mengirim request ke Ollama
        # Ollama library membutuhkan input gambar dalam bytes/path
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[image_bytes] # Kirim raw bytes langsung
        )
        
        text_result = response['response'].strip()
        
        # --- PEMBERSIHAN PAKSA (REGEX) ---
        clean_result = re.sub(r'^(Baik|Tentu|Berikut|Halo|Hai|Oke).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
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

def clean_text(text):
    if not text: return ""
    return re.sub(r'\s+', ' ', text).strip()

def scrape_desk_layanan(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # Ambil semua paragraf <p> untuk dipindai secara berurutan
    paragraphs = content_div.find_all('p')
    
    # State Variable: Menyimpan judul konteks terakhir yang ditemukan
    current_context_title = "Dokumen Desk Layanan Umum"
    
    print(f"[*] Memindai {len(paragraphs)} elemen paragraf...")

    for p in paragraphs:
        # 1. CEK JUDUL KONTEKS (Tag <strong>)
        strong_tag = p.find('strong')
        if strong_tag:
            text = clean_text(strong_tag.get_text())
            if len(text) > 3:
                current_context_title = text
                print(f"\n[Konteks Baru] -> {current_context_title}")
            
            # Lanjut ke paragraf berikutnya kecuali ada gambar di baris yang sama
            if not p.find('img'):
                continue

        # 2. CEK GAMBAR (Tag <img>)
        images = p.find_all('img')
        if images:
            for img in images:
                src = img.get('src')
                if not src: continue
                
                # Filter URL valid
                if not src.startswith('http'): continue

                print(f"   -> Menemukan gambar: {src.split('/')[-1]}")
                
                # Download Gambar
                try:
                    img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=20)
                    if img_resp.status_code == 200:
                        # Analisa AI dengan Ollama
                        ai_desc = get_ollama_description(img_resp.content)
                        
                        item = {
                            "kategori": "Desk Layanan & Fasilitas",
                            "judul_gambar": current_context_title,
                            "url_gambar": src,
                            "deskripsi_ai": ai_desc,
                            # Teks Gabungan untuk RAG
                            "rag_text": f"Fasilitas Layanan PPID: {current_context_title}. Deskripsi Visual: {ai_desc}"
                        }
                        
                        extracted_data.append(item)
                        print(f"      [AI Result]: {ai_desc[:80].replace(chr(10), ' ')}...")
                        
                        # Tidak perlu sleep lama karena ini local, tapi tetap diberi jeda kecil agar CPU nafas
                        time.sleep(1)
                        
                except Exception as e:
                    print(f"      [!] Gagal download/proses gambar: {e}")

    return extracted_data

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} data visual tersimpan di '{OUTPUT_FILE}'")

# --- EXECUTION ---
html_snippet = """
<div id="content">
    <p><strong>Desk Layanan PPID (Non Elektronik)</strong></p>
    <p><a href="#"><img src="https://ppid.bojonegorokab.go.id/wp-content/uploads/2025/04/Desk-ppid3-1024x628.jpeg"></a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_desk_layanan(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode (Koneksi Gagal) ---")
        results = scrape_desk_layanan(html_snippet)
        save_to_jsonl(results)
