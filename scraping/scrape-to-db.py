import requests
from bs4 import BeautifulSoup
import time
import json
import os
from datetime import datetime

# ==============================================================================
# FUNGSI-FUNGSI UTAMA UNTUK SCRAPING
# ==============================================================================

def dapatkan_jumlah_halaman(category_url):
    """Mengunjungi halaman pertama kategori untuk mendeteksi jumlah total halaman."""
    print(f"Mendeteksi jumlah halaman dari: {category_url}")
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(category_url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        paginator = soup.find('div', class_='paginator')
        if not paginator:
            print("Paginator tidak ditemukan, diasumsikan hanya ada 1 halaman.")
            return 1
            
        page_links = paginator.find_all('a')
        highest_page = 1
        for link in page_links:
            if link.text.isdigit():
                page_num = int(link.text)
                if page_num > highest_page:
                    highest_page = page_num
        
        print(f"Ditemukan {highest_page} halaman.")
        return highest_page
    except requests.exceptions.RequestException as e:
        print(f"Gagal mendeteksi jumlah halaman: {e}. Menggunakan default 1 halaman.")
        return 1

def dapatkan_link_dari_halaman_list(page_url):
    """Mengunjungi URL halaman daftar berita dan mengumpulkan semua link artikel."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(page_url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        links = [item['href'] for item in soup.select('h2.entry-title a')]
        return links
    except requests.exceptions.RequestException as e:
        print(f"Gagal mengakses halaman list {page_url}: {e}")
        return []

def ekstrak_info_berita_lengkap(article_url):
    """Mengekstrak semua metadata relevan dari halaman berita."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(article_url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        article_container = soup.find('article')
        if not article_container:
            print(f"  -> Peringatan: Tag <article> tidak ditemukan di {article_url}")
            return None

        published_date, author, tags = None, "Penulis tidak ditemukan", []
        
        meta_container = article_container.find('div', class_='entry-meta')
        if meta_container:
            time_element = meta_container.find('time', class_='entry-date')
            if time_element and 'datetime' in time_element.attrs:
                published_date = time_element['datetime']
            author_element = meta_container.find('a', class_='author')
            if author_element:
                author = author_element.get_text(strip=True)

        if 'class' in article_container.attrs:
            tags = [cls[4:].replace('-', ' ') for cls in article_container['class'] if cls.startswith('tag-')]

        breadcrumbs = article_container.find('div', class_='hr-breadcrumbs')
        if breadcrumbs: breadcrumbs.decompose()

        title_element = article_container.find('h1', class_='entry-title')
        judul = title_element.get_text(strip=True) if title_element else "Judul tidak ditemukan"
        if title_element: title_element.decompose()

        konten = ""
        search_area = article_container.find('div', class_='entry-content') or article_container
        paragraphs = search_area.find_all('p')
        if paragraphs:
            konten = '\n\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        if not konten:
            print(f"  -> Peringatan: Konten tidak dapat diekstrak dari {article_url}")
            konten = "Konten tidak dapat diekstrak"
            
        return {
            "judul": judul, 
            "konten": konten, 
            "sumber_url": article_url,
            "published_date": published_date, 
            "author": author, 
            "tags": tags,
            "last_updated": datetime.now().isoformat()
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping artikel {article_url}: {e}")
        return None

def ekstrak_info_halaman_statis(url, default_kategori):
    """Mengekstrak konten bersih dari halaman statis (non-berita)."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        content_div = soup.find('div', id='content')
        if not content_div:
            print(f"  -> Peringatan: Div #content tidak ditemukan di {url}")
            return None

        breadcrumbs = content_div.find('div', class_='hr-breadcrumbs')
        if breadcrumbs: breadcrumbs.decompose()
        
        title_element = content_div.find('h1')
        judul = title_element.get_text(strip=True) if title_element else default_kategori
        if title_element: title_element.decompose()
        
        konten = content_div.get_text(separator='\n', strip=True)
        
        return {
            'judul_halaman': judul, 
            'konten_lengkap': konten,
            'sumber_url': url, 
            "kategori": default_kategori,
            "last_updated": datetime.now().isoformat()
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping halaman {url}: {e}")
        return None

# ==============================================================================
# FUNGSI-FUNGSI PEMBUNGKUS UNTUK SETIAP TUGAS
# ==============================================================================

def muat_data_json_yang_ada(filename):
    """Membaca file JSON jika ada dan mengembalikan datanya beserta set URL."""
    if not os.path.exists(filename):
        print(f"File '{filename}' tidak ditemukan. Akan membuat file baru.")
        return [], set()
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Membuat 'set' dari semua 'sumber_url' untuk pengecekan duplikat yang sangat cepat
            url_set = {item['sumber_url'] for item in data}
            print(f"Berhasil memuat {len(data)} artikel yang sudah ada dari '{filename}'.")
            return data, url_set
    except (json.JSONDecodeError, IOError) as e:
        print(f"Gagal membaca '{filename}': {e}. Memulai dengan data kosong.")
        return [], set()

def jalankan_scrape_berita(base_url, output_filename, kategori_manual):
    """
    Fungsi generik yang DIMODIFIKASI dengan logika pembaruan cerdas.
    """
    # Langkah 1: Muat data yang sudah ada
    data_lama, url_yang_ada = muat_data_json_yang_ada(output_filename)
    artikel_baru = []

    total_halaman = dapatkan_jumlah_halaman(base_url)

    print(f"\nMemulai scraping untuk kategori '{kategori_manual}'...")
    
    # Loop Luar: Mengunjungi setiap halaman
    for nomor_halaman in range(1, total_halaman + 1):
        if nomor_halaman == 1:
            url_halaman_list = base_url
        else:
            url_halaman_list = f"{base_url}page/{nomor_halaman}/"

        print(f"\n--- Memeriksa Halaman Daftar Berita #{nomor_halaman}/{total_halaman} ---")
        
        article_links = dapatkan_link_dari_halaman_list(url_halaman_list)
        if not article_links:
            print(f"Tidak ada link ditemukan di halaman {nomor_halaman}. Berhenti."); break
        
        print(f"Ditemukan {len(article_links)} artikel. Memeriksa artikel baru...")
        ditemukan_artikel_lama_di_halaman_ini = False

        # Loop Dalam: Memeriksa setiap link di halaman
        for link in article_links:
            # Langkah 2: Cek apakah link sudah ada
            if link in url_yang_ada:
                ditemukan_artikel_lama_di_halaman_ini = True
                continue # Lewati link ini karena sudah ada

            # Langkah 3: Jika link baru, scrape datanya
            print(f"  -> Artikel Baru Ditemukan! Scraping: {link}")
            hasil_scrape = ekstrak_info_berita_lengkap(link)
            if hasil_scrape:
                hasil_final = {
                    "judul": hasil_scrape.get("judul"),
                    "konten": hasil_scrape.get("konten"),
                    "sumber_url": hasil_scrape.get("sumber_url"),
                    "published_date": hasil_scrape.get("published_date"),
                    "author": hasil_scrape.get("author"),
                    "kategori": kategori_manual,
                    "tags": hasil_scrape.get("tags")
                }
                artikel_baru.append(hasil_final)
            time.sleep(1)

        # Langkah 4: Optimisasi - jika kita menemukan artikel lama, hentikan pencarian
        if ditemukan_artikel_lama_di_halaman_ini:
            print(f"\nArtikel yang sudah ada ditemukan di halaman {nomor_halaman}.")
            print("Mengasumsikan semua artikel selanjutnya juga sudah ada. Menghentikan pencarian.")
            break
    
    # Langkah 5: Gabungkan dan simpan data
    if not artikel_baru:
        print(f"\n--- Tidak ada artikel baru yang ditemukan untuk kategori '{kategori_manual}' ---")
    else:
        print(f"\n--- Scraping Kategori '{kategori_manual}' Selesai ---")
        print(f"Total artikel baru yang ditemukan: {len(artikel_baru)}")
        # Gabungkan data baru dengan data lama (artikel baru diletakkan di bagian atas)
        data_lengkap = artikel_baru + data_lama
        simpan_ke_json(data_lengkap, output_filename)
        print(f"File '{output_filename}' telah diperbarui dengan {len(artikel_baru)} artikel baru.")

def jalankan_scrape_profil(output_filename):
    """Fungsi khusus untuk scraping semua halaman Profil PPID."""
    print("\nMemulai scraping untuk semua halaman Profil PPID...")
    urls_profil = [
        "https://ppid.bojonegorokab.go.id/profil-ppid/", "https://ppid.bojonegorokab.go.id/lambang-daerah/",
        "https://ppid.bojonegorokab.go.id/video-profil/", "https://ppid.bojonegorokab.go.id/visi-misi/",
        "https://ppid.bojonegorokab.go.id/struktur/", "https://ppid.bojonegorokab.go.id/tugas-fungsi/",
        "https://ppid.bojonegorokab.go.id/bagan/", "https://ppid.bojonegorokab.go.id/sk-ppid-2025/",
        "https://ppid.bojonegorokab.go.id/aset-ppid/", "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/"
    ]
    semua_data_profil = []
    for url in urls_profil:
        print(f"  -> Scraping: {url}")
        hasil = ekstrak_info_halaman_statis(url, "Profil PPID")
        if hasil:
            semua_data_profil.append(hasil)
        time.sleep(1)
    
    print("\n--- Scraping Profil PPID Selesai ---")
    print(f"Total halaman berhasil dikumpulkan: {len(semua_data_profil)}")
    simpan_ke_json(semua_data_profil, output_filename)

def jalankan_scrape_halaman_statis(url, output_filename, kategori_manual):
    """Fungsi generik untuk scraping satu halaman statis."""
    print(f"\nMemulai scraping untuk halaman '{kategori_manual}'...")
    print(f"  -> Scraping: {url}")
    hasil = ekstrak_info_halaman_statis(url, kategori_manual)
    if hasil:
        simpan_ke_json([hasil], output_filename)
        print(f"--- Scraping Halaman '{kategori_manual}' Selesai ---")

# ==============================================================================
# FUNGSI PEMBANTU
# ==============================================================================

def simpan_ke_json(data, filename):
    """Menyimpan data (list of dict) ke dalam file JSON."""
    print(f"\nMenyimpan data ke dalam file: {filename}")
    try:
        output_dir = os.path.dirname(filename)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        with open(filename, mode='w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print("Data berhasil disimpan!")
    except IOError as e:
        print(f"Gagal menyimpan file: {e}")

# ==============================================================================
# MENU UTAMA DAN EKSEKUSI
# ==============================================================================

def tampilkan_menu():
    """Menampilkan menu pilihan scraping kepada user."""
    print("\n=============================================")
    print("   SCRAPER ALL-IN-ONE PPID BOJONEGORO")
    print("=============================================")
    print("Pilih data yang ingin Anda scrape:")
    print("\n--- KATEGORI BERITA ---")
    print("1. Berita 'Serta Merta' (243 halaman)")
    print("2. Berita 'Covid-19' (183 halaman)")
    print("3. Berita 'Uncategorized' (22 halaman)")
    print("\n--- HALAMAN STATIS ---")
    print("4. Profil PPID (Semua halaman profil)")
    print("5. Informasi Dikecualikan")
    print("6. Hak Pemohon Informasi")
    print("7. Form Permohonan Informasi")
    print("8. Form Keberatan")
    print("\n--- OPSI LAIN ---")
    print("9. Jalankan Semua Scraping") 
    print("\n0. Keluar")
    print("=============================================")
    return input("Masukkan pilihan Anda (0-9): ")

def main():
    """Fungsi utama untuk menjalankan program."""
    OUTPUT_DIR = "output_json"

    while True:
        pilihan = tampilkan_menu()
        
        if pilihan == '1':
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/serta-merta/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_serta_merta.json'), "Serta Merta")
        elif pilihan == '2':
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/serta-merta/covid-19/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_covid19.json'), "Covid-19")
        elif pilihan == '3':
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/uncategorized/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_uncategorized.json'), "Uncategorized")
        elif pilihan == '4':
            jalankan_scrape_profil(os.path.join(OUTPUT_DIR, 'hasil_scraping_profil_ppid.json'))
        elif pilihan == '5':
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/informasi-dikecualikan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_informasi_dikecualikan.json'), "Informasi Dikecualikan")
        elif pilihan == '6':
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/hak-pemohon-informasi/", os.path.join(OUTPUT_DIR, 'hasil_scraping_hak_pemohon_informasi.json'), "Hak Pemohon Informasi")
        elif pilihan == '7':
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/form-permohonan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_form_permohonan_informasi.json'), "Form Permohonan Informasi")
        elif pilihan == '8':
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/form-keberatan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_form_keberatan.json'), "Form Keberatan")
        elif pilihan == '9':
            print("\n--- MEMULAI SEMUA TUGAS SCRAPING SECARA BERURUTAN ---")
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/serta-merta/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_serta_merta.json'), "Serta Merta")
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/serta-merta/covid-19/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_covid19.json'), "Covid-19")
            jalankan_scrape_berita("https://ppid.bojonegorokab.go.id/category/uncategorized/", os.path.join(OUTPUT_DIR, 'hasil_scraping_berita_uncategorized.json'), "Uncategorized")
            jalankan_scrape_profil(os.path.join(OUTPUT_DIR, 'hasil_scraping_profil_ppid.json'))
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/informasi-dikecualikan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_informasi_dikecualikan.json'), "Informasi Dikecualikan")
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/hak-pemohon-informasi/", os.path.join(OUTPUT_DIR, 'hasil_scraping_hak_pemohon_informasi.json'), "Hak Pemohon Informasi")
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/form-permohonan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_form_permohonan_informasi.json'), "Form Permohonan Informasi")
            jalankan_scrape_halaman_statis("https://ppid.bojonegorokab.go.id/form-keberatan/", os.path.join(OUTPUT_DIR, 'hasil_scraping_form_keberatan.json'), "Form Keberatan")
            print("\n--- SEMUA TUGAS SCRAPING TELAH SELESAI ---")
        elif pilihan == '0':
            print("Terima kasih telah menggunakan scraper. Keluar dari program.")
            break
        else:
            print("Pilihan tidak valid. Silakan masukkan angka dari 0 hingga 9.")
        
        input("\nTekan Enter untuk kembali ke menu...")

if __name__ == "__main__":
    main()
