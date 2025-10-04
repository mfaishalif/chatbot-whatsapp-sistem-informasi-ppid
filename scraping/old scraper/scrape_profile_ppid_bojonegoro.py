import requests
from bs4 import BeautifulSoup
import time
import json

def ekstrak_konten_profil(url):
    """
    Versi TERBARU: Mengunjungi URL, menghapus breadcrumbs dan judul,
    lalu mengekstrak judul terpisah dan konten yang bersih.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # 1. Cari container utama konten
        content_div = soup.find('div', id='content')

        if not content_div:
            print(f"  -> Peringatan: Div #content tidak ditemukan di {url}")
            return None

        # 2. Cari dan hapus elemen breadcrumbs
        breadcrumbs = content_div.find('div', class_='hr-breadcrumbs')
        if breadcrumbs:
            breadcrumbs.decompose()

        # 3. Cari elemen judul (h1)
        title_element = content_div.find('h1')
        
        # 4. Ambil teks judul sebelum menghapusnya
        judul = title_element.get_text(strip=True) if title_element else "Judul tidak ditemukan"
        
        # 5. Hapus judul dari konten
        if title_element:
            title_element.decompose()
        
        # 6. Ekstrak sisa teks dari content_div yang sudah sangat bersih
        konten = content_div.get_text(separator='\n', strip=True)

        return {
            'judul_halaman': judul,
            'konten_lengkap': konten,
            'sumber_url': url,
            "kategori": "Profil PPID"
        }

    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal mengakses {url}: {e}")
        return None

# --- ALUR UTAMA ---
if __name__ == "__main__":
    urls_profil = [
        "https://ppid.bojonegorokab.go.id/profil-ppid/",
        "https://ppid.bojonegorokab.go.id/lambang-daerah/",
        "https://ppid.bojonegorokab.go.id/video-profil/",
        "https://ppid.bojonegorokab.go.id/visi-misi/",
        "https://ppid.bojonegorokab.go.id/struktur/",
        "https://ppid.bojonegorokab.go.id/tugas-fungsi/",
        "https://ppid.bojonegorokab.go.id/bagan/",
        "https://ppid.bojonegorokab.go.id/sk-ppid-2025/",
        "https://ppid.bojonegorokab.go.id/aset-ppid/",
        "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/"
    ]

    data_profil_lengkap = []
    
    print("--- Memulai Proses Scraping Profil PPID ---")

    for url in urls_profil:
        print(f"Mengambil data dari: {url}")
        
        hasil = ekstrak_konten_profil(url)
        if hasil:
            data_profil_lengkap.append(hasil)
        
        time.sleep(1)

    print("\n--- Proses Scraping Selesai ---")
    print(f"Berhasil mengumpulkan data dari {len(data_profil_lengkap)} halaman profil.")

    nama_file_output = 'hasil_scrape_profile_ppid_bojonegoro.json'
    print(f"Menyimpan data ke dalam file: {nama_file_output}")

    with open(nama_file_output, 'w', encoding='utf-8') as f:
        json.dump(data_profil_lengkap, f, ensure_ascii=False, indent=4)

    print("Data profil berhasil disimpan!")