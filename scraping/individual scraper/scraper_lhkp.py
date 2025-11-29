import requests
from bs4 import BeautifulSoup
import urllib3
import json
import re

# Matikan warning SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
TARGET_URL = "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/"
OUTPUT_FILE = "dataset_lhkpn_bojonegoro_fix.jsonl"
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
    # Ganti karakter aneh dan spasi ganda
    text = text.replace('\xa0', ' ').replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', text).strip()

def extract_lhkpn_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    content_div = soup.find('div', id='content') or soup.find('body')
    
    # Ambil semua paragraf
    paragraphs = content_div.find_all('p')
    
    documents = []
    
    # State Variables
    current_year_context = "Tidak Diketahui"
    last_text_buffer = "" # Menyimpan teks paragraf sebelumnya (untuk judul yang terpisah)
    
    print(f"[*] Memindai {len(paragraphs)} paragraf...")

    for p in paragraphs:
        # PENTING: separator=" " menggabungkan baris <br> dengan spasi, bukan menempelkannya
        raw_text = p.get_text(separator=" ", strip=True) 
        clean_content = clean_text(raw_text)
        
        link_tag = p.find('a')
        
        # --- 1. DETEKSI HEADER TAHUN (Konteks) ---
        if "Laporan Harta Kekayaan" in clean_content and "Tahun 20" in clean_content:
            year_match = re.search(r'Tahun (\d{4})', clean_content)
            if year_match:
                current_year_context = year_match.group(1)
                print(f"\n[Tahun Konteks] -> {current_year_context}")
            # Reset buffer karena ini header, bukan judul dokumen
            last_text_buffer = "" 
            continue

        # --- 2. JIKA ADA LINK ---
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            link_text = clean_text(link_tag.get_text())
            
            # Filter URL Sampah
            if "elhkpn.kpk.go.id" in url or not url.startswith('http'):
                continue
                
            final_title = ""
            
            # LOGIKA PENENTUAN JUDUL
            
            # KASUS A: Inline (Judul ada di sebelah kiri link "Download")
            # Contoh: "Pj Bupati Bojonegoro 2024 – Download"
            # Kita cek panjang teks. Jika jauh lebih panjang dari kata "Download", berarti inline.
            if len(clean_content) > len(link_text) + 5: 
                final_title = clean_content.replace(link_text, "").strip()
                # Bersihkan karakter sisa seperti dash di akhir
                final_title = re.sub(r'[-–]\s*$', '', final_title).strip()
            
            # KASUS B: Terpisah (Mengambil dari Buffer Paragraf Sebelumnya)
            # Contoh: 
            # <p>Atasan PPID<br>ANDIK...</p> (Disimpan di last_text_buffer)
            # <p><a>Download</a></p> (Saat ini di sini)
            elif last_text_buffer:
                final_title = last_text_buffer
                last_text_buffer = "" # Reset agar tidak terpakai ulang salah
            
            # Fallback jika gagal
            if not final_title:
                final_title = f"Dokumen LHKPN {current_year_context}"

            # Simpan Data
            doc_item = {
                "kategori": "LHKPN Pejabat",
                "tahun": current_year_context,
                "judul": final_title,
                "url": url,
                # Teks RAG yang kaya konteks
                "rag_text": f"LHKPN Tahun {current_year_context}. Detail Pejabat: {final_title}."
            }
            
            documents.append(doc_item)
            print(f"   + [Doc] {final_title[:60]}...") # Print pendek saja biar rapi

        # --- 3. JIKA TEKS SAJA (Buffer untuk Judul Berikutnya) ---
        elif clean_content:
            # Abaikan teks kosong atau terlalu pendek yang tidak bermakna
            if len(clean_content) > 3:
                last_text_buffer = clean_content
                # print(f"     (Buffer): {last_text_buffer[:40]}...")

    return documents

def save_to_jsonl(data):
    if not data: return
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for entry in data:
            json.dump(entry, f, ensure_ascii=False)
            f.write('\n')
    print(f"\n[Selesai] {len(data)} dokumen LHKPN disimpan ke '{OUTPUT_FILE}'")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        return extract_lhkpn_data(html_source)
    return []

# --- Eksekusi ---
html_snippet = """
<div id="content">
    <p><strong>Laporan Harta Kekayaan Pejabat Negara Pimpinan Badan Publik Tahun 2025</strong></p>
    
    <p><strong>Bupati Bojonegoro 2025</strong></p>
    <p><a href="http://file1.pdf">Download</a></p>
    
    <p><strong>Atasan PPID</strong><br>
       PJ Sekertaris Daerah Selaku Atasan PPID Bojonegoro 2025<br>
       ANDIK SUDJARWO (Tanggal Penyampaian : 10 Januari 2025)</p>
    <p><a href="http://file2.pdf">Download</a></p>

    <p><strong>Ketua PPID</strong><br>
       Kepala Dinas Kominfo Bojonegoro Selaku Ketua PPID Utama Bojonegoro 2025<br>
       HERI WIDODO (Tanggal Penyampaian : 20 Januari 2025)</p>
    <p><a href="http://file3.pdf">Download</a></p>
</div>
"""

if __name__ == "__main__":
    # UNCOMMENT Baris di bawah ini untuk live scraping
    url = TARGET_URL
    html_source = fetch_page_html(url)

    if html_source:
        results = extract_lhkpn_data(html_source)
        save_to_jsonl(results)
    else:
        print("--- Demo Mode ---")
        results = extract_lhkpn_data(html_snippet)
        save_to_jsonl(results)
