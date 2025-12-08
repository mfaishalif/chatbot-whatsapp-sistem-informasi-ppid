import json
import re
import requests
from bs4 import BeautifulSoup
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/dip-bojonegoro/"
OUTPUT_FILE = "dataset_rag_bojonegoro_lengkap.jsonl"

def fetch_page_html(url):
    """Mengambil HTML dari URL menggunakan requests."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, verify=False, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"[!] Error fetching URL {url}: {e}")
        return None

def extract_header_documents(html_source):
    """
    Mengambil dokumen DIP Tahunan yang ada di bagian atas (paragraf),
    bukan di dalam tabel.
    """
    print("    -> Memindai dokumen header (DIP Tahunan)...")
    soup = BeautifulSoup(html_source, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    header_docs = []
    
    if not content_div:
        return header_docs

    # Cari semua paragraf <p> yang punya link <a>
    paragraphs = content_div.find_all('p')
    
    for p in paragraphs:
        link_tag = p.find('a')
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            title = link_tag.get_text(strip=True)
            
            # Filter: Hanya ambil yang mengandung kata "DIP" dan "Tahun"
            # Ini untuk menghindari link navigasi atau sampah lain
            if "DIP" in title and "Tahun" in title:
                
                # Ekstrak Tahun menggunakan Regex (misal: 2025)
                tahun_match = re.search(r'(\d{4})', title)
                tahun = tahun_match.group(1) if tahun_match else ""
                
                # Buat format RAG standar
                doc_item = {
                    "metadata": {
                        "kategori": "DIP Tahunan",
                        "tahun": tahun,
                        "bentuk": "Softcopy (PDF)",
                        "retensi": "Permanen", # Asumsi default untuk dokumen tahunan
                        "source_url": TARGET_URL
                    },
                    "title": title,
                    "text": f"Dokumen Informasi Publik (DIP) Tahunan untuk Kabupaten Bojonegoro Tahun {tahun}. Judul: {title}.",
                    "url": url
                }
                
                header_docs.append(doc_item)
                print(f"       + [Header Doc] {title}")
                
    return header_docs

def extract_all_table_rows(html_source):
    """Mengambil SEMUA data dari tabel HTML (karena DataTables client-side memuat semua row)."""
    soup = BeautifulSoup(html_source, 'html.parser')
    table = soup.find('table', id='tablepress-27')
    
    rows_data = []
    if not table: 
        print("    [!] Tabel tablepress-27 tidak ditemukan.")
        return rows_data

    tbody = table.find('tbody')
    if tbody:
        print(f"    -> Mengekstrak baris tabel...")
        for tr in tbody.find_all('tr'):
            cells = []
            for td in tr.find_all(['td']):
                link_tag = td.find('a')
                cell_text = td.get_text(strip=True)
                
                if link_tag and link_tag.get('href'):
                    url = link_tag.get('href')
                    if not cell_text: cell_text = link_tag.get_text(strip=True) or "Download"
                    cells.append(f"{cell_text}__URL__{url}")
                else:
                    cells.append(cell_text)
            if cells:
                rows_data.append(cells)
    
    print(f"       + {len(rows_data)} baris tabel ditemukan.")
    return rows_data

def scrape_data(target_url=TARGET_URL):
    print(f"[*] Memulai Scraping: {target_url}")
    html_source = fetch_page_html(target_url)
    
    if not html_source:
        return [], []

    # --- LANGKAH 1: Ambil Dokumen Header ---
    header_documents = extract_header_documents(html_source)

    # --- LANGKAH 2: Ambil Data Tabel (Semua Row) ---
    all_raw_rows = extract_all_table_rows(html_source)
    
    return header_documents, all_raw_rows

def transform_table_to_rag(raw_rows):
    """Membersihkan data tabel dan mengubahnya ke format RAG."""
    clean_documents = []
    current_category = "Umum"
    
    for row in raw_rows:
        if not row or not any(row): continue
        
        # Mapping Kolom (0:No, 1:Judul, 2:Ringkasan, 3:PJ, 4:Waktu, 11:Download)
        col_judul = row[1] if len(row) > 1 else ""
        col_ringkasan = row[2] if len(row) > 2 else ""
        col_download = row[11] if len(row) > 11 else ""

        # Deteksi Header Kategori
        is_category_header = (len(col_ringkasan) < 3) and (len(col_judul) > 3)
        if is_category_header:
            current_category = col_judul.replace("__URL__", "").split("http")[0].strip()
            continue

        if len(col_judul) > 2:
            doc_url = ""
            doc_judul_bersih = col_judul
            
            if "__URL__" in col_download:
                parts = col_download.split("__URL__")
                doc_url = parts[1]
            elif "__URL__" in col_judul:
                parts = col_judul.split("__URL__")
                doc_judul_bersih = parts[0]
                doc_url = parts[1]

            semantic_text = (
                f"Dokumen Informasi Publik kategori '{current_category}'. "
                f"Judul: {doc_judul_bersih}. "
                f"Ringkasan: {col_ringkasan or 'Tidak ada ringkasan'}. "
                f"Penanggung Jawab: {row[3] if len(row)>3 else '-'}."
            )

            if not doc_url:
                # Skip items without URL
                continue

            doc_item = {
                "metadata": {
                    "kategori": current_category,
                    "tahun": row[4] if len(row)>4 else "",
                    "bentuk": row[5] if len(row)>5 else "",
                    "retensi": row[10] if len(row)>10 else "",
                    "source_url": TARGET_URL
                },
                "title": doc_judul_bersih,
                "text": semantic_text,
                "url": doc_url
            }
            clean_documents.append(doc_item)
            
    return clean_documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] Total {len(data)} dokumen (Header + Tabel) disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    header_docs, table_raw_rows = scrape_data(url)
    table_docs = transform_table_to_rag(table_raw_rows)
    
    final_results = []
    for item in header_docs + table_docs:
        flat_item = {
            "judul": item.get("title", ""),
            "rag_text": item.get("text", ""),
            "url": item.get("url", ""),
            "kategori": item.get("metadata", {}).get("kategori", "Informasi Publik"),
            "tahun": item.get("metadata", {}).get("tahun", ""),
            "tipe_data": "Dokumen Publik"
        }
        final_results.append(flat_item)
        
    return final_results

# --- Eksekusi Utama ---
if __name__ == "__main__":
    # 1. Scrape (Header + Table)
    header_docs, table_raw_rows = scrape_data()
    
    # 2. Transform Tabel
    table_docs = transform_table_to_rag(table_raw_rows)
    
    # 3. Gabungkan Semua Data
    final_dataset = header_docs + table_docs
    
    # 4. Simpan
    save_to_jsonl(final_dataset)
