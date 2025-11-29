import requests
from bs4 import BeautifulSoup
import csv
import re
import argparse
import urllib3

# Matikan warning SSL karena web pemerintah sering expired/self-signed
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- Konfigurasi ---
OUTPUT_FILE = "data_rup_fix.csv"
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

def extract_rup_data(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Target div content
    content_div = soup.find('div', id='content') or soup.find('body')
    
    # Ambil semua tag paragraf <p>
    paragraphs = content_div.find_all('p')
    
    extracted_data = []
    current_year_context = "Tahun Tidak Diketahui"

    print(f"[*] Memindai {len(paragraphs)} elemen...")

    for p in paragraphs:
        text_content = p.get_text(strip=True) # Ambil teks bersih
        link_tag = p.find('a')

        # --- LOGIKA 1: CEK LINK DULU (Prioritas Utama) ---
        # Kita cek apakah paragraf ini punya link dokumen
        if link_tag and link_tag.get('href'):
            url = link_tag.get('href')
            title = link_tag.get_text(strip=True)
            
            # Validasi URL
            if url.startswith('http'):
                # Format Judul: Tambahkan konteks tahun jika belum ada di judul
                final_title = title
                # Hanya tempelkan konteks tahun jika judulnya tidak mengandung tahun tersebut
                if current_year_context not in title:
                    final_title = f"{title} ({current_year_context})"

                extracted_data.append({
                    'title': final_title,
                    'url': url
                })
                print(f"    [+] Ditemukan: {title}")
                
                # PENTING: Jangan gunakan 'continue' di sini jika struktur HTMLnya 
                # mungkin menaruh header dan link di baris yang sama (jarang, tapi aman)
        
        # --- LOGIKA 2: CEK HEADER TAHUN (Prioritas Kedua) ---
        # Hanya dijalankan untuk update konteks, tidak membatalkan pengambilan link
        # Syarat Header: Mengandung "Tahun 20", Panjang teks < 60 karakter, TIDAK punya link
        elif "Tahun 20" in text_content and len(text_content) < 60 and not link_tag:
            current_year_context = text_content
            # Bersihkan teks (misal: hapus 'Last Update...') untuk jadi label yang rapi
            if "(" in current_year_context:
                current_year_context = current_year_context.split("(")[0].strip()
            print(f"    [i] Konteks Tahun Terupdate: {current_year_context}")

    return extracted_data

def save_to_csv(data):
    if not data:
        print("[-] Tidak ada data yang ditemukan.")
        return

    try:
        with open(OUTPUT_FILE, mode='w', newline='', encoding='utf-8') as file:
            fieldnames = ['title', 'url']
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        print(f"\n[OK] Sukses! {len(data)} data tersimpan di '{OUTPUT_FILE}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan CSV: {e}")

def scrape(url: str):
    """
    Fungsi entry point untuk sistem backend.
    """
    html_source = fetch_page_html(url)
    if html_source:
        results = extract_rup_data(html_source)
        # Format for RAG
        rag_data = []
        for item in results:
            rag_item = {
                "kategori": "Rencana Umum Pengadaan",
                "judul": item['title'],
                "url": item['url'],
                "rag_text": f"Dokumen Rencana Umum Pengadaan (RUP). Judul: {item['title']}."
            }
            rag_data.append(rag_item)
        return rag_data
    return []

# --- Eksekusi ---
if __name__ == "__main__":
    # URL Target
    url = "https://ppid.bojonegorokab.go.id/rencana-umum-pengadaan-rup/"
    
    # Jalankan Scraper
    html_source = fetch_page_html(url)
    if html_source:
        results = extract_rup_data(html_source)
        save_to_csv(results)
