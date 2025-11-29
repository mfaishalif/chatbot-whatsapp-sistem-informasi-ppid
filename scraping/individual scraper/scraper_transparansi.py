import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/transparansi-anggaran/"
OUTPUT_FILE = "dataset_transparansi_anggaran.jsonl"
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

def extract_budget_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # Ambil Judul Halaman sebagai Kategori
    h1_tag = content_div.find('h1')
    page_category = clean_text(h1_tag.get_text()) if h1_tag else "Transparansi Anggaran"
    
    print(f"[*] Memindai halaman: {page_category}...")
    
    # Ambil paragraf yang berisi link
    paragraphs = content_div.find_all('p')

    for p in paragraphs:
        link_tag = p.find('a')
        
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            raw_title = clean_text(link_tag.get_text())
            
            # Filter link sampah (jika ada)
            if not url.startswith('http'): continue

            # --- PEMBERSIHAN JUDUL ---
            # Hapus kata-kata perintah seperti "(Klik Disini)"
            clean_title = raw_title.replace("(Klik Disini)", "").replace("Klik Disini", "").strip()
            
            # Jika setelah dibersihkan judulnya kosong, gunakan teks default
            if not clean_title:
                clean_title = "Portal Transparansi Anggaran"

            doc_item = {
                "kategori": page_category,
                "judul": clean_title,
                "url": url,
                "tipe_data": "Portal Eksternal", # Karena link menuju website lain (bpkad)
                # Teks semantik untuk RAG
                "rag_text": f"Informasi {page_category}. Link menuju: {clean_title}. Sumber data: {url}"
            }
            
            documents.append(doc_item)
            print(f"   + [Link] {clean_title}")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} data tersimpan di '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_budget_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content">
    <h1>Transparansi APBD</h1>
    <p><a href="http://bpkad.bojonegorokab.go.id/publikasi">Transparasi Anggaran Kabupaten Bojonegoro (Klik Disini)</a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk live scraping
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_budget_data(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = extract_budget_data(html_snippet)
        save_to_jsonl(results)
