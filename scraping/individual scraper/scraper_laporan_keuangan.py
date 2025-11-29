import requests
from bs4 import BeautifulSoup
import re
import json
import urllib3

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/laporan-keuangan/"
OUTPUT_FILE = "dataset_laporan_keuangan.jsonl"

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

def extract_metadata(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    # Ambil semua paragraf
    paragraphs = content_div.find_all('p')
    
    extracted_data = []
    print(f"[*] Memindai {len(paragraphs)} paragraf...")

    for p in paragraphs:
        link_tag = p.find('a')
        
        # Logika: Judul ada di teks paragraf, Link ada di tag <a>
        if link_tag and link_tag.get('href'):
            original_url = link_tag.get('href')
            full_text = p.get_text()           # Misal: "Laporan 2024 - Download"
            link_text = link_tag.get_text()    # Misal: "Download"
            
            # 1. Bersihkan judul (Hapus kata "Download" dari teks utama)
            title = full_text.replace(link_text, "").strip()
            # Hapus karakter sisa seperti dash (-) di akhir
            title = re.sub(r'[\u2013\u2014-]\s*$', '', title).strip()
            
            if not title or len(title) < 5:
                title = "Dokumen Tanpa Judul"
            
            # 2. Filter URL valid
            if not original_url.startswith('http'):
                continue

            # 3. Ekstrak tahun dari judul (Metadata)
            year_match = re.search(r'(20\d{2})', title)
            tahun = year_match.group(1) if year_match else "Tidak Diketahui"

            # 4. Susun Data JSONL untuk RAG
            data_item = {
                'kategori': 'Laporan Keuangan',
                'tahun': tahun,
                'judul': title,
                'url': original_url,
                'rag_text': f"Laporan Keuangan Pemerintah Kabupaten Bojonegoro Tahun {tahun}. Dokumen: {title}."
            }
            
            extracted_data.append(data_item)
            print(f"    [+] Ditemukan: {title}")

    return extracted_data

def save_to_jsonl(data):
    if not data:
        print("[-] Tidak ada data untuk disimpan.")
        return

    try:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            for item in data:
                json.dump(item, f, ensure_ascii=False)
                f.write('\n')
        print(f"\n[OK] Sukses! {len(data)} dokumen tersimpan di '{OUTPUT_FILE}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan JSONL: {e}")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_metadata(html_source)
    return []

if __name__ == "__main__":
    # Eksekusi Otomatis
    html_source = fetch_page_html(TARGET_URL)
    
    if html_source:
        results = extract_metadata(html_source)
        save_to_jsonl(results)
