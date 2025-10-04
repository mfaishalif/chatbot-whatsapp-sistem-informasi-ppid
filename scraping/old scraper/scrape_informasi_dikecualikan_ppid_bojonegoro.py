import requests
from bs4 import BeautifulSoup
import json

def scrape_informasi_dikecualikan(url):
    """
    Versi TERBARU: Mengunjungi URL, menghapus breadcrumbs dan judul,
    lalu mengekstrak judul terpisah dan konten yang bersih.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # 1. Cari container utama
        content_div = soup.find('div', id='content')
        if not content_div:
            print(f"Error: Div dengan id='content' tidak ditemukan di {url}")
            return None

        # 2. Cari dan hapus breadcrumbs
        breadcrumbs = content_div.find('div', class_='hr-breadcrumbs')
        if breadcrumbs:
            breadcrumbs.decompose()

        # 3. Cari, simpan teksnya, lalu hapus judul
        title_element = content_div.find('h1')
        judul = title_element.get_text(strip=True) if title_element else "Informasi Dikecualikan"
        if title_element:
            title_element.decompose()
        
        # 4. Ekstrak sisa konten yang sudah bersih
        konten = content_div.get_text(separator='\n', strip=True)

        return {
            'judul_halaman': judul,
            'konten_lengkap': konten,
            'sumber_url': url,
            "kategori": "Informasi Dikecualikan"
        }

    except requests.exceptions.RequestException as e:
        print(f"Gagal mengakses URL {url}: {e}")
        return None

# --- ALUR UTAMA ---
if __name__ == "__main__":
    target_url = "https://ppid.bojonegorokab.go.id/informasi-dikecualikan/"
    print("--- Memulai Proses Scraping Halaman 'Informasi Dikecualikan' ---")
    print(f"Target: {target_url}")

    data_dikecualikan = scrape_informasi_dikecualikan(target_url)

    if data_dikecualikan:
        nama_file_output = 'hasil_scrape_informasi_dikecualikan_ppid_bojonegoro.json'
        print(f"Menyimpan data ke dalam file: {nama_file_output}")
        with open(nama_file_output, 'w', encoding='utf-8') as f:
            json.dump([data_dikecualikan], f, ensure_ascii=False, indent=4)
        print("--- Proses Scraping Selesai ---")
        print("Data berhasil disimpan dalam format JSON!")
    else:
        print("--- Proses Scraping Gagal ---")