import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL (situs pemerintah sering expired SSL-nya)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/regulasi/"
OUTPUT_FILE = "dataset_regulasi_bojonegoro.jsonl"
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
    """Membersihkan teks dari spasi berlebih dan label (New)"""
    if not text: return ""
    text = text.replace("(New)", "").replace("&nbsp;", " ")
    return re.sub(r'\s+', ' ', text).strip()

def extract_regulations_robust(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    # Ambil semua elemen H3 (Kategori) dan P (Isi) secara berurutan
    elements = content_div.find_all(['h3', 'p'])
    
    regulasi_list = []
    
    # --- STATE VARIABLES ---
    current_category = "Umum"
    last_doc = None  # Pointer ke dokumen terakhir yang sedang diproses
    
    print(f"[*] Memindai {len(elements)} elemen HTML...")

    for el in elements:
        
        # 1. JIKA HEADER KATEGORI (<h3>)
        if el.name == 'h3':
            cat_text = clean_text(el.get_text())
            if len(cat_text) > 3:
                current_category = cat_text
                last_doc = None # Reset pointer karena ganti kategori
                print(f"\n[Kategori Baru] -> {current_category}")
            continue

        # 2. JIKA PARAGRAF KONTEN (<p>)
        if el.name == 'p':
            link_tag = el.find('a')
            raw_text = clean_text(el.get_text())
            
            # Skip paragraf kosong
            if not raw_text: continue

            # --- KASUS A: Paragraf ini memiliki LINK ---
            if link_tag and link_tag.get('href'):
                url = link_tag.get('href')
                title = clean_text(link_tag.get_text())
                
                # Deteksi deskripsi inline (Teks setelah link di paragraf yang sama)
                # Contoh: <p><a>Judul</a> <br> Tentang bla bla</p>
                desc_inline = clean_text(raw_text.replace(title, ""))

                new_doc = {
                    "kategori": current_category,
                    "judul": title,
                    "url": url,
                    "deskripsi": desc_inline,
                    "tipe": "Dokumen Download"
                }
                
                regulasi_list.append(new_doc)
                last_doc = new_doc # Set sebagai dokumen aktif terakhir
                print(f"   + [Link] {title[:40]}...")

            # --- KASUS B: Paragraf TANPA LINK (Teks Saja) ---
            else:
                # Cek: Apakah ini deskripsi lanjutan dari dokumen sebelumnya?
                # Ciri: Dimulai dengan kata "Tentang", "Hal", atau dokumen sebelumnya belum punya deskripsi lengkap
                is_continuation = False
                
                if last_doc:
                    lower_text = raw_text.lower()
                    if lower_text.startswith("tentang") or lower_text.startswith("hal "):
                        is_continuation = True
                
                if is_continuation and last_doc:
                    # Gabungkan ke deskripsi dokumen sebelumnya
                    last_doc['deskripsi'] += " " + raw_text
                    last_doc['deskripsi'] = clean_text(last_doc['deskripsi'])
                    # print(f"     -> Update Deskripsi: {raw_text[:30]}...")
                
                else:
                    # Ini adalah ENTRI BARU tapi tidak punya link (misal: Daftar Kecamatan/SKPD)
                    new_doc = {
                        "kategori": current_category,
                        "judul": raw_text,
                        "url": "", # Kosong karena teks saja
                        "deskripsi": "",
                        "tipe": "Informasi Teks"
                    }
                    regulasi_list.append(new_doc)
                    last_doc = new_doc
                    print(f"   + [Teks] {raw_text[:40]}...")

    return regulasi_list

def save_to_jsonl(data):
    if not data: return
    
    # Format ulang untuk RAG agar lebih "bercerita"
    rag_ready_data = []
    
    for item in data:
        # Konstruksi teks semantik
        full_text = f"Regulasi Kategori '{item['kategori']}'. Judul: {item['judul']}."
        if item['deskripsi']:
            full_text += f" Deskripsi: {item['deskripsi']}."
        
        item['rag_content'] = full_text
        rag_ready_data.append(item)

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in rag_ready_data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
            
    print(f"\n[Selesai] {len(data)} data berhasil disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        results = extract_regulations_robust(html_source)
        # Format ulang untuk RAG agar lebih "bercerita" (mirip save_to_jsonl)
        rag_ready_data = []
        for item in results:
            full_text = f"Regulasi Kategori '{item['kategori']}'. Judul: {item['judul']}."
            if item['deskripsi']:
                full_text += f" Deskripsi: {item['deskripsi']}."
            item['rag_text'] = full_text # Use standard key 'rag_text'
            rag_ready_data.append(item)
        return rag_ready_data
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content" class="content" role="main">
    <h3>Peraturan Umum</h3>
    <p><a href="http://file1.pdf">Peraturan No 1</a></p>
    <p>Tentang Standar Layanan</p>
    
    <h3>SKPD Kecamatan (Tanpa Link)</h3>
    <p>Kecamatan Malo Nomor 13 TAHUN 2015</p>
    <p>Kecamatan Bubulan Nomor 12</p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk scraping website ASLI
    url = TARGET_URL
    html_source = fetch_page_html(url)
    
    if html_source:
        results = extract_regulations_robust(html_source)
        save_to_jsonl(results)
    else:
        # Fallback ke demo jika gagal connect
        print("Gagal koneksi, menjalankan demo snippet...")
        results = extract_regulations_robust(html_snippet)
        save_to_jsonl(results)
