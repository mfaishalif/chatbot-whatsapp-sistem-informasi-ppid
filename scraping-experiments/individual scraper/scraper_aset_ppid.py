import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/aset-ppid/"
OUTPUT_FILE = "dataset_aset_ppid.jsonl"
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

def extract_asset_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # Ambil semua paragraf <p>
    paragraphs = content_div.find_all('p')
    
    print(f"[*] Memindai {len(paragraphs)} paragraf...")

    for p in paragraphs:
        # 1. Cek Link (Prioritas Utama)
        link_tag = p.find('a')
        
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            text_content = clean_text(p.get_text()) # Teks full paragraf (misal "Data Aset 2016 - Download")
            link_text = clean_text(link_tag.get_text()) # Teks link saja (misal "Download")
            
            # --- FILTER PENTING ---
            # Kita TIDAK mau link yang berisi gambar (jpg, jpeg, png)
            # KECUALI jika link tersebut adalah link Google Drive (yang seringkali tidak punya ekstensi .pdf di URLnya)
            is_image_link = any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif'])
            is_drive_link = "drive.google.com" in url
            
            # Skip jika ini murni link ke gambar (bukan dokumen)
            if is_image_link and not is_drive_link:
                continue

            # Skip jika link kosong atau anchor
            if not url or url.startswith('#'): continue

            # --- LOGIKA JUDUL ---
            final_title = ""
            
            # Kasus 1: Teks Link sudah deskriptif (misal: "Data Aset PPID 2025")
            if len(link_text) > 5 and "Download" not in link_text:
                final_title = link_text
            
            # Kasus 2: Teks Link cuma "Download", ambil teks paragraf
            # Contoh: "Data Aset ... 2016 - Download"
            else:
                final_title = text_content.replace(link_text, "").replace("–", "").strip()
                if not final_title: final_title = link_text # Fallback
            
            # Bersihkan judul dari kata "Download" di awal
            if final_title.lower().startswith("download"):
                final_title = final_title[8:].strip()
                
            # Tambahkan konteks "Aset PPID" jika judul terlalu pendek
            if len(final_title) < 10:
                final_title = f"Dokumen Aset PPID ({final_title})"

            # --- EKSTRAKSI TAHUN ---
            # Coba cari tahun (4 digit) di judul untuk metadata
            year_match = re.search(r'(20\d{2})', final_title)
            tahun = year_match.group(1) if year_match else "Tidak Diketahui"

            doc_item = {
                "kategori": "Aset PPID",
                "tahun": tahun,
                "judul": final_title,
                "url": url,
                "rag_text": f"Dokumen Aset PPID Kabupaten Bojonegoro Tahun {tahun}. Judul: {final_title}."
            }
            
            documents.append(doc_item)
            print(f"   + [Doc] {final_title} ({tahun})")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dokumen Aset disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_asset_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content">
    <p><a href="https://drive.google.com/file/d/123">Data Aset PPID 2025</a></p>
    <p><iframe src="..."></iframe></p>
    <p><a href="asset2021.pdf">Data Aset PPID 2021</a></p>
    <p><a href="aset2020.pdf">Download Aset PPID 2020</a><a href="gambar.jpg"><img src="gambar.jpg"></a></p>
    <p><strong>Data Aset Dinas Kominfo Bojonegoro Tahun 2016</strong> – <a href="aset2016.pdf"><strong>Download</strong></a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk scraping website ASLI
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_asset_data(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = extract_asset_data(html_snippet)
        save_to_jsonl(results)
