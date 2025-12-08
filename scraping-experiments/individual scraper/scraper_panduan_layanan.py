import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/panduan-layanan-ppid/"
OUTPUT_FILE = "dataset_panduan_ppid.jsonl"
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

def extract_guide_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # 1. Cari Header Utama Dokumen (<h2>)
    # Di struktur HTML ini, judul dokumen ada di <h2>
    headers = content_div.find_all('h2')
    
    print(f"[*] Memindai {len(headers)} seksi panduan...")

    for h2 in headers:
        title = clean_text(h2.get_text())
        description = ""
        doc_url = ""
        
        # 2. Cari elemen saudara (siblings) setelah h2
        # Kita akan meloop elemen setelah <h2> sampai ketemu <iframe> atau header berikutnya
        next_elem = h2.find_next_sibling()
        
        while next_elem:
            # Stop jika ketemu header lain (artinya ganti topik)
            if next_elem.name in ['h1', 'h2', 'h3']:
                break
            
            # Cek apakah elemen ini berisi IFRAME (Link Dokumen)
            iframe = next_elem.find('iframe')
            if iframe and iframe.get('src'):
                raw_url = iframe.get('src')
                
                # Trik: Ubah link '/preview' menjadi '/view' agar lebih berguna bagi user
                if "drive.google.com" in raw_url and "/preview" in raw_url:
                    doc_url = raw_url.replace("/preview", "/view")
                else:
                    doc_url = raw_url
                
                # Jika ketemu URL, kita anggap satu paket dokumen selesai
                break 
            
            # Jika elemen ini paragraf teks biasa, anggap sebagai deskripsi
            elif next_elem.name == 'p':
                text_content = clean_text(next_elem.get_text())
                if text_content:
                    description += text_content + " "
            
            # Lanjut ke elemen berikutnya
            next_elem = next_elem.find_next_sibling()

        # Simpan jika URL ditemukan
        if doc_url:
            if not description:
                description = "Panduan lengkap layanan informasi PPID."

            doc_item = {
                "kategori": "Panduan Layanan",
                "tahun": "2025", # Default current year karena tidak ada info tahun
                "judul": title,
                "deskripsi": description.strip(),
                "url": doc_url,
                "rag_text": f"Dokumen Panduan Layanan PPID. Judul: {title}. Deskripsi: {description.strip()}."
            }
            
            documents.append(doc_item)
            print(f"   + [Doc] {title}")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dokumen Panduan disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_guide_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content" class="content" role="main">
    <h1>Panduan Layanan PPID</h1>
    
    <h2>E-Book Panduan Layanan Informasi PPID</h2>
    <p>Silahkan baca E-Book berikut untuk mendapat informasi seputar layanan PPID, mulai dari klasifikasi informasi, tata cara permohonan informasi, keberatan informasi, dan masih banyak lagi.</p>
    <p><iframe src="https://drive.google.com/file/d/1oXgnJ_V4HuVHycnKKuCLqRIFxTwhgTN8/preview" width="100%" height="480"></iframe></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk live scraping
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_guide_data(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = extract_guide_data(html_snippet)
        save_to_jsonl(results)
