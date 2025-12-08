import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/sk-ppid-2025/"
OUTPUT_FILE = "dataset_sk_ppid.jsonl"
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

def extract_sk_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    documents = []
    
    # Ambil judul halaman utama (<h1>) sebagai konteks kategori
    page_title = soup.find('h1')
    category_context = clean_text(page_title.get_text()) if page_title else "SK PPID"
    
    # Ambil semua paragraf
    paragraphs = content_div.find_all('p')
    
    print(f"[*] Memindai {len(paragraphs)} paragraf...")

    for p in paragraphs:
        link_tag = p.find('a')
        
        # Cek apakah paragraf ini berisi Link Download
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            link_text = clean_text(link_tag.get_text())
            
            # Filter URL tidak valid
            if not url.startswith('http') or "drive.google.com" in url:
                # Kadang link download adalah link drive, kita ambil jika itu link 'view' bukan iframe
                if "preview" in url: continue 

            # Tentukan Judul Dokumen
            final_title = link_text
            
            # Bersihkan kata-kata perintah seperti "Klik Disini" atau "Download"
            remove_words = ["Klik Disini", "Download", "Unduh", "View"]
            for word in remove_words:
                if final_title.lower().startswith(word.lower()):
                    final_title = final_title[len(word):].strip()
            
            # Jika judul kosong setelah dibersihkan, gunakan konteks halaman
            if not final_title:
                final_title = category_context

            # Deteksi Tahun dari Judul
            year_match = re.search(r'(20\d{2})', final_title)
            tahun = year_match.group(1) if year_match else "2025" # Default ke 2025 sesuai URL

            doc_item = {
                "kategori": "SK PPID",
                "tahun": tahun,
                "judul": final_title,
                "url": url,
                "rag_text": f"Dokumen Keputusan (SK) PPID Kabupaten Bojonegoro Tahun {tahun}. Judul: {final_title}."
            }
            
            documents.append(doc_item)
            print(f"   + [Doc] {final_title}")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dokumen SK PPID disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_sk_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content" class="content" role="main">
    <h1>SK PPID 2025</h1>
    <p>SK PPID</p>
    <p><iframe src="..."></iframe></p>
    <p><a href="http://ppid.bojonegorokab.go.id/wp-content/uploads/2025/07/SK-PPID-Utama-Bojonegoro-2025.pdf">Klik Disini SK PPID TAHUN 2025</a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk live scraping
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_sk_data(html_source)
        save_to_jsonl(results)
    else:
        # Demo Mode
        print("--- Demo Mode ---")
        results = extract_sk_data(html_snippet)
        save_to_jsonl(results)
