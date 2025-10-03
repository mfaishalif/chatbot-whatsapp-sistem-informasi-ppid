import requests
from bs4 import BeautifulSoup
import time
import json

def dapatkan_link_dari_halaman_list(page_url):
    """
    Mengunjungi URL halaman daftar berita dan mengumpulkan semua link artikel.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(page_url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        links = []
        for item in soup.select('h2.entry-title a'):
            links.append(item['href'])
        return links
    except requests.exceptions.RequestException as e:
        print(f"Gagal mengakses halaman list {page_url}: {e}")
        return []

def ekstrak_info_dari_url(article_url):
    """
    Versi FINAL: Mengekstrak semua metadata relevan termasuk tanggal, penulis, dan tag.
    Juga membersihkan konten dari breadcrumbs dan judul.
    """
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(article_url, headers=headers, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        article_container = soup.find('article')
        if not article_container:
            print(f"  -> Peringatan: Tag <article> tidak ditemukan di {article_url}")
            return None

        # Ekstraksi Metadata
        published_date = None
        author = "Penulis tidak ditemukan"
        tags = []

        # Ekstraksi Tanggal dan Penulis
        meta_container = article_container.find('div', class_='entry-meta')
        if not meta_container:
             meta_container = article_container.find('div', class_='hr-breadcrumbs')

        if meta_container:
            time_element = meta_container.find('time', class_='entry-date')
            if time_element and time_element.has_attr('datetime'):
                published_date = time_element['datetime']

            author_element = meta_container.find('a', class_='author')
            if author_element:
                author = author_element.get_text(strip=True)
        
        # Ekstraksi Tags dari class di tag <article>
        if article_container.has_attr('class'):
            all_classes = article_container['class']
            for cls in all_classes:
                if cls.startswith('tag-'):
                    tag = cls[4:].replace('-', ' ')
                    tags.append(tag)

        # Hapus breadcrumbs
        breadcrumbs = article_container.find('div', class_='hr-breadcrumbs')
        if breadcrumbs:
            breadcrumbs.decompose()

        # Ekstrak, simpan, lalu hapus judul
        title_element = article_container.find('h1', class_='entry-title')
        judul = title_element.get_text(strip=True) if title_element else "Judul tidak ditemukan"
        if title_element:
            title_element.decompose()

        # Ekstrak konten bersih
        konten = ""
        content_div = article_container.find('div', class_='entry-content')
        search_area = content_div if content_div else article_container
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
            "kategori": "Covid-19",
            "tags": tags
        }

    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping artikel {article_url}: {e}")
        return None

# --- ALUR UTAMA ---
if __name__ == "__main__":
    base_url = "https://ppid.bojonegorokab.go.id/category/serta-merta/covid-19/page/"
    total_halaman = 183
    semua_data_berita_covid = []

    for nomor_halaman in range(1, total_halaman + 1):
        url_halaman_list = f"{base_url}{nomor_halaman}/"
        print(f"\n--- Memproses Halaman Daftar Berita Covid-19 #{nomor_halaman}/{total_halaman} ---")
        article_links = dapatkan_link_dari_halaman_list(url_halaman_list)
        if not article_links:
            print(f"Tidak ada link ditemukan di halaman {nomor_halaman}. Lanjut...")
            time.sleep(1)
            continue
        print(f"Ditemukan {len(article_links)} artikel di halaman ini. Mulai scraping:")

        for link in article_links:
            print(f"  -> Scraping: {link}")
            hasil_scrape = ekstrak_info_dari_url(link)
            if hasil_scrape:
                semua_data_berita_covid.append(hasil_scrape)
            time.sleep(1)

    print("\n======================================")
    print("=== PROSES SCRAPING COVID-19 SELESAI ===")
    print(f"Total berita yang berhasil dikumpulkan: {len(semua_data_berita_covid)}")
    print("======================================")

    nama_file_output = 'hasil_scrape_berita_covid-19_ppid_bojonegoro.json'
    print(f"\nMenyimpan data ke dalam file: {nama_file_output}")

    with open(nama_file_output, mode='w', encoding='utf-8') as file_json:
        json.dump(semua_data_berita_covid, file_json, ensure_ascii=False, indent=4)

    print("Data berhasil disimpan dalam format JSON!")