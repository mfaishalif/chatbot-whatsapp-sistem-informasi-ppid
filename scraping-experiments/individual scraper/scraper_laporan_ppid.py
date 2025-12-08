import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/laporan/"
OUTPUT_FILE = "dataset_laporan_ppid.jsonl"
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
    # Hapus karakter non-breaking space dan dash aneh
    text = text.replace(u'\xa0', u' ').replace('–', '').replace('-', '')
    return re.sub(r'\s+', ' ', text).strip()

def extract_report_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # Cari semua link (<a>)
    # Kita fokus mencari link yang teksnya "Download" atau url-nya mengarah ke file
    links = content_div.find_all('a')
    
    print(f"[*] Memindai {len(links)} link potensial...")

    for link in links:
        url = link.get('href')
        link_text = clean_text(link.get_text())
        
        # Filter: Hanya ambil link yang valid (http) dan relevan (bukan navigasi/home)
        if not url or not url.startswith('http'): continue
        
        # Ciri-ciri link dokumen laporan:
        # 1. Teks link adalah "Download"
        # 2. Atau URL mengandung 'drive.google.com' atau ekstensi '.pdf'
        is_doc_link = "download" in link_text.lower() or "drive.google" in url or url.lower().endswith('.pdf')
        
        if not is_doc_link: continue

        final_title = ""
        
        # --- LOGIKA PENCARIAN JUDUL (BACKWARDS TRAVERSAL) ---
        # Kita melihat elemen apa yang ada TEPAT SEBELUM link ini.
        
        # Langkah 1: Cek Previous Sibling (Saudara sebelumnya)
        # Loop untuk melewati elemen sampah seperti <p></p>, <br>, atau <div></div> kosong
        prev_node = link.previous_sibling
        
        while prev_node:
            # Jika node adalah string/teks dan tidak kosong, itu judulnya!
            if isinstance(prev_node, str) and len(prev_node.strip()) > 3:
                final_title = clean_text(prev_node)
                break
            
            # Jika node adalah Tag HTML, cek apakah ada teks di dalamnya
            if hasattr(prev_node, 'get_text'):
                text_in_node = clean_text(prev_node.get_text())
                if len(text_in_node) > 3:
                    final_title = text_in_node
                    break
            
            # Mundur lagi ke elemen sebelumnya
            prev_node = prev_node.previous_sibling

        # Langkah 2: Jika Backwards Traversal gagal, coba cek Parent
        # (Kasus: <p>Judul Dokumen <a href>Download</a></p>)
        if not final_title:
            parent_text = clean_text(link.parent.get_text())
            # Hapus kata "Download" dari teks parent untuk mendapatkan judul
            final_title = parent_text.replace(link_text, "").strip()

        # --- BERSIHKAN JUDUL ---
        # Seringkali judul menyisakan dash di akhir (misal "Laporan 2024 –")
        final_title = re.sub(r'[-–]\s*$', '', final_title).strip()
        
        # Jika judul masih kosong atau terlalu pendek, skip (mungkin link sampah)
        if len(final_title) < 5: continue

        # --- EKSTRAK TAHUN ---
        year_match = re.search(r'(20\d{2})', final_title)
        tahun = year_match.group(1) if year_match else "Tidak Diketahui"

        doc_item = {
            "kategori": "Laporan PPID",
            "tahun": tahun,
            "judul": final_title,
            "url": url,
            "rag_text": f"Dokumen Laporan PPID Kabupaten Bojonegoro Tahun {tahun}. Judul: {final_title}."
        }
        
        # Cek duplikasi sebelum append
        if not any(d['url'] == url for d in documents):
            documents.append(doc_item)
            print(f"   + [Doc] {final_title} ({tahun})")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dokumen laporan disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_report_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content">
    LAPORAN PPID TAHUN 2024 – <a href="https://drive.google.com/file/d/123">Download</a>
    <p></p>
    <div class="wpb_text_column"></div>
    LAPORAN PPID TAHUN 2023 – <a href="https://drive.google.com/file/d/456">Download</a>
    <p>Flashback PPID Bojonegoro Tahun 2016 – <a href="http://ppid.../flashback.pdf">Download</a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk live scraping
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_report_data(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = extract_report_data(html_snippet)
        save_to_jsonl(results)
