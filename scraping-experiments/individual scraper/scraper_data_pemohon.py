import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/data-pemohon-informasi/"
OUTPUT_FILE = "dataset_pemohon_informasi.jsonl"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def fetch_page_html(url):
    print(f"[*] Menghubungi server: {url}")
    try:
        response = requests.get(url, headers=HEADERS, timeout=30, verify=False)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"[!] Gagal mengambil halaman: {e}")
        return None

def clean_text(text):
    if not text: return ""
    return re.sub(r'\s+', ' ', text).strip()

def extract_applicant_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # Strategi: Cari semua tag <a> yang berisi teks "Daftar Permohonan" atau "Daftar Permohon"
    # Berdasarkan snippet HTML, judul dibungkus dalam tag <a> (meski tanpa href)
    
    # Kita cari semua elemen teks yang mengandung kata kunci tersebut
    potential_titles = content_div.find_all('a')
    
    print(f"[*] Memindai {len(potential_titles)} elemen judul...")

    for tag in potential_titles:
        text = clean_text(tag.get_text())
        
        # Validasi: Apakah ini benar header judul?
        if "daftar" in text.lower() and ("permohon" in text.lower() or "informasi" in text.lower()):
            
            # Cari IFRAME terdekat setelah judul ini
            # find_next('iframe') akan mencari iframe selanjutnya di dokumen HTML
            iframe = tag.find_next('iframe')
            
            if iframe and iframe.get('src'):
                raw_url = iframe.get('src')
                
                # --- KLASIFIKASI TIPE DATA ---
                doc_type = "Tidak Diketahui"
                final_url = raw_url
                
                # Tipe 1: Google Sheets (Spreadsheet)
                if "docs.google.com/spreadsheets" in raw_url:
                    doc_type = "Google Spreadsheet (Dataset)"
                    # URL Spreadsheet biasanya sudah benar, tidak perlu diubah
                
                # Tipe 2: Google Drive File (PDF/Image)
                elif "drive.google.com" in raw_url:
                    doc_type = "File Dokumen"
                    # Ubah preview ke view agar bisa didownload
                    if "/preview" in raw_url:
                        final_url = raw_url.replace("/preview", "/view")
                
                # Ekstrak Tahun dari Judul
                year_match = re.search(r'(20\d{2})', text)
                tahun = year_match.group(1) if year_match else "Tidak Diketahui"
                
                # Pastikan iframe ini benar-benar milik judul ini (jaraknya dekat)
                # Kita cek parentnya, tapi untuk aman kita ambil saja asumsi urutannya benar
                
                # Cek duplikasi (kadang iframe yang sama terdeteksi 2x jika HTML berantakan)
                is_duplicate = any(d['url'] == final_url for d in documents)
                if is_duplicate: continue

                doc_item = {
                    "kategori": "Data Pemohon Informasi",
                    "tahun": tahun,
                    "judul": text,
                    "tipe_data": doc_type,
                    "url": final_url,
                    # Text untuk RAG: Memberitahu LLM bahwa ini link ke dataset luar
                    "rag_text": f"Dataset Pemohon Informasi Publik Tahun {tahun}. Tipe: {doc_type}. Link Sumber: {final_url}"
                }
                
                documents.append(doc_item)
                print(f"   + [Data] {text} ({doc_type})")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dataset disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_applicant_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content">
    <p><a>Daftar Permohon Informasi Tahun 2025</a></p>
    <p><iframe src="https://docs.google.com/spreadsheets/d/e/2PACX-1vTxo0iTT8MsaKbuaN2l2X24CU5DGv_ZZR7ttQHj2mSxqCasvc-fyHQcbZl-164BTeqb3HqIIhec5Q6W/pubhtml?widget=true&amp;headers=false"></iframe></p>
    
    <p><a>Daftar Permohonan Informasi Tahun 2019</a><br>
       <iframe src="https://drive.google.com/file/d/1eAXyuetYdzXTt-zG8X68ZnfmnxeXiwj0/preview"></iframe><br>
       <a>Daftar Permohon Informasi Tahun 2018</a><br>
       <iframe src="https://drive.google.com/file/d/1cY8ueyhwoN6U_7pnqGCdswsshj6-OEpq/preview"></iframe>
    </p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk scraping website ASLI
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_applicant_data(html_source)
        save_to_jsonl(results)
    else:
        print("--- Demo Mode ---")
        results = extract_applicant_data(html_snippet)
        save_to_jsonl(results)
