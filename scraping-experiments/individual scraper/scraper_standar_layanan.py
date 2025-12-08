import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re
import os
import ollama  # Import library Ollama
from PIL import Image
from io import BytesIO
import time

# --- KONFIGURASI OLLAMA ---
OLLAMA_MODEL = "qwen2.5vl:3b"  # Nama model di Ollama Local

# --- Konfigurasi Scraper ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/standar-layanan/"
OUTPUT_FILE = "dataset_standar_layanan_final.jsonl"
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
        1. Jika foto ruangan: Deskripsikan fasilitas fisik yang terlihat secara objektif.
        2. Jika foto dokumen/buku: Tulis ulang teks yang terbaca (OCR) apa adanya.
        3. Jika foto lainnya: Jelaskan apa yang terlihat.
        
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

def scrape_standar_layanan(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    extracted_data = []
    
    # 1. AMBIL INFORMASI TEKS UMUM (Alamat, Email, dll)
    print("[*] Mengekstrak Informasi Teks...")
    paragraphs = content_div.find_all('p')
    
    for p in paragraphs:
        # Cek apakah p ini berisi gambar (kita handle terpisah nanti)
        if p.find('img'):
            continue
            
        # Ambil teks (separator newline untuk alamat yang pakai <br>)
        text = p.get_text(separator="\n", strip=True)
        
        # Filter paragraf kosong atau header dokumen
        if len(text) > 10 and not text.startswith("SK Standar") and not text.startswith("Standar Operasional"):
            item = {
                "kategori": "Informasi Layanan",
                "tipe": "Teks",
                "konten": text,
                "rag_text": f"Informasi Standar Layanan PPID: {text.replace('\n', '. ')}"
            }
            extracted_data.append(item)
            print(f"   + [Info] {text[:50]}...")

    # 2. AMBIL GAMBAR & PROSES DENGAN GEMINI
    print("\n[*] Mengekstrak & Menganalisa Gambar...")
    images = content_div.find_all('img')
    
    for img in images:
        src = img.get('src')
        if not src: continue
        
        # Filter gambar kecil/icon/logo wordpress
        if "logo" in src or "icon" in src or "wp-image" not in img.get('class', []):
            # Kita coba filter lebih ketat, hanya ambil gambar konten
            pass
        
        # Filter tambahan: pastikan URL valid
        if not src.startswith('http'): continue

        print(f"   -> Menemukan gambar: {src.split('/')[-1]}")
        
        # Download Gambar ke Memory (RAM)
        try:
            img_resp = requests.get(src, headers=HEADERS, verify=False, timeout=20)
            if img_resp.status_code == 200:
                # Panggil AI Ollama
                ai_description = get_ollama_description(img_resp.content)
                
                item = {
                    "kategori": "Media Visual",
                    "tipe": "Gambar (AI Analyzed)",
                    "url_gambar": src,
                    "deskripsi_ai": ai_description,
                    "rag_text": f"Informasi visual dari gambar di halaman layanan: {ai_description}"
                }
                extracted_data.append(item)
                print(f"      [AI Result]: {ai_description[:100]}...")
                
                # Jeda sedikit agar tidak kena rate limit (walaupun 2.0 flash cepat)
                time.sleep(2) 
        except Exception as e:
            print(f"      [!] Gagal download gambar: {e}")

    # 3. AMBIL DOKUMEN SOP (Biasanya dalam list <ul><li>)
    print("\n[*] Mengekstrak Dokumen SOP...")
    lists = content_div.find_all('ul')
    for ul in lists:
        items = ul.find_all('li')
        for li in items:
            link_tag = li.find('a')
            if link_tag:
                title = clean_text(link_tag.get_text())
                url = link_tag.get('href')
                
                # Ambil deskripsi (teks setelah link di dalam <li>)
                full_text = clean_text(li.get_text())
                description = full_text.replace(title, "").strip()
                
                if not description:
                    description = "Dokumen SOP Layanan PPID"

                item = {
                    "kategori": "Dokumen SOP",
                    "tipe": "File PDF",
                    "judul": title,
                    "url": url,
                    "rag_text": f"Dokumen SOP PPID. Judul: {title}. Deskripsi: {description}"
                }
                extracted_data.append(item)
                print(f"   + [SOP] {title[:50]}...")

    return extracted_data

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} data tersimpan di '{OUTPUT_FILE}'")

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
        return scrape_standar_layanan(html)
    return []

# --- EXECUTION ---
if __name__ == "__main__":
    # UNCOMMENT untuk Live Scraping
    url = TARGET_URL
    html_source = fetch_page(url)
    
    if html_source:
        results = scrape_standar_layanan(html_source)
        save_to_jsonl(results)
    else:
        print("Gagal mengambil halaman.")
