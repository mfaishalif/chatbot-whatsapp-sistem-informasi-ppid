import requests
from bs4 import BeautifulSoup
import time
import os
from datetime import datetime
from typing import List, Dict, Any, Callable

from sqlmodel import Session
from app.models.knowledge_base import KnowledgeBase
from app.crud.knowledge_base import create_or_update_item

# ==============================================================================
# FUNGSI-FUNGSI UTAMA UNTUK SCRAPING
# ==============================================================================

def dapatkan_jumlah_halaman(category_url: str) -> int:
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

def dapatkan_link_dari_halaman_list(page_url: str) -> List[str]:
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

def ekstrak_info_berita_lengkap(article_url: str) -> Dict[str, Any] | None:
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

        published_date_str, author, tags = None, "Penulis tidak ditemukan", []
        
        meta_container = article_container.find('div', class_='entry-meta')
        if meta_container:
            time_element = meta_container.find('time', class_='entry-date')
            if time_element and 'datetime' in time_element.attrs:
                published_date_str = time_element['datetime']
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
            
        published_date = None
        if published_date_str:
            try:
                published_date = datetime.fromisoformat(published_date_str.replace('Z', '+00:00'))
            except ValueError:
                pass # Keep published_date as None if parsing fails

        return {
            "judul": judul, 
            "konten": konten, 
            "sumber_url": article_url,
            "published_date": published_date, 
            "author": author, 
            "tags": tags,
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping artikel {article_url}: {e}")
        return None

def ekstrak_info_halaman_statis(url: str, default_kategori: str) -> Dict[str, Any] | None:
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
            'judul': judul, 
            'konten': konten,
            'sumber_url': url, 
            "kategori": default_kategori,
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping halaman {url}: {e}")
        return None

# ==============================================================================
# FUNGSI-FUNGUSI PEMBUNGKUS UNTUK SETIAP TUGAS
# ==============================================================================

def jalankan_scrape_berita(base_url: str, kategori_manual: str, session: Session):
    """Fungsi generik untuk scraping berita dengan logika pembaruan cerdas."""
    print(f"\nMemulai scraping untuk kategori '{kategori_manual}'...")
    
    total_halaman = dapatkan_jumlah_halaman(base_url)
    scraped_count = 0

    for nomor_halaman in range(1, total_halaman + 1):
        url_halaman_list = f"{base_url}page/{nomor_halaman}/" if nomor_halaman > 1 else base_url
        print(f"\n--- Memeriksa Halaman Daftar Berita #{nomor_halaman}/{total_halaman} ---")
        
        article_links = dapatkan_link_dari_halaman_list(url_halaman_list)
        if not article_links:
            print(f"Tidak ada link ditemukan di halaman {nomor_halaman}. Berhenti."); break
        
        print(f"Ditemukan {len(article_links)} artikel. Memproses...")

        for link in article_links:
            print(f"  -> Scraping: {link}")
            hasil_scrape = ekstrak_info_berita_lengkap(link)
            if hasil_scrape:
                kb_item = KnowledgeBase(
                    title=hasil_scrape.get("judul", ""),
                    content=hasil_scrape.get("konten", ""),
                    source_url=hasil_scrape.get("sumber_url", ""),
                    published_date=hasil_scrape.get("published_date"),
                    author=hasil_scrape.get("author"),
                    category=kategori_manual,
                    tags=hasil_scrape.get("tags", []),
                    is_manual_input=False
                )
                create_or_update_item(kb_item, session)
                scraped_count += 1
            time.sleep(1)
    
    print(f"\n--- Scraping Kategori '{kategori_manual}' Selesai. Total {scraped_count} item diproses. ---")

def jalankan_scrape_profil(session: Session):
    """Fungsi khusus untuk scraping semua halaman Profil PPID."""
    print("\nMemulai scraping untuk semua halaman Profil PPID...")
    urls_profil = [
        "https://ppid.bojonegorokab.go.id/profil-ppid/", "https://ppid.bojonegorokab.go.id/lambang-daerah/",
        "https://ppid.bojonegorokab.go.id/video-profil/", "https://ppid.bojonegorokab.go.id/visi-misi/",
        "https://ppid.bojonegorokab.go.id/struktur/", "https://ppid.bojonegorokab.go.id/tugas-fungsi/",
        "https://ppid.bojonegorokab.go.id/bagan/", "https://ppid.bojonegorokab.go.id/sk-ppid-2025/",
        "https://ppid.bojonegorokab.go.id/aset-ppid/", "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/"
    ]
    scraped_count = 0
    for url in urls_profil:
        print(f"  -> Scraping: {url}")
        hasil = ekstrak_info_halaman_statis(url, "Profil PPID")
        if hasil:
            kb_item = KnowledgeBase(
                title=hasil.get("judul", ""),
                content=hasil.get("konten", ""),
                source_url=hasil.get("sumber_url", ""),
                category=hasil.get("kategori", "Profil"),
                is_manual_input=False
            )
            create_or_update_item(kb_item, session)
            scraped_count += 1
        time.sleep(1)
    
    print(f"\n--- Scraping Profil PPID Selesai. Total {scraped_count} item diproses. ---")

def jalankan_scrape_halaman_statis(url: str, kategori_manual: str, session: Session):
    """Fungsi generik untuk scraping satu halaman statis."""
    print(f"\nMemulai scraping untuk halaman '{kategori_manual}'...")
    print(f"  -> Scraping: {url}")
    hasil = ekstrak_info_halaman_statis(url, kategori_manual)
    if hasil:
        kb_item = KnowledgeBase(
            title=hasil.get("judul", ""),
            content=hasil.get("konten", ""),
            source_url=hasil.get("sumber_url", ""),
            category=hasil.get("kategori", kategori_manual),
            is_manual_input=False
        )
        create_or_update_item(kb_item, session)
        print(f"--- Scraping Halaman '{kategori_manual}' Selesai. 1 item diproses. ---")
    else:
        print(f"--- Scraping Halaman '{kategori_manual}' Selesai. Tidak ada item diproses. ---")

# ==============================================================================
# ENTRY POINT UNTUK EKSEKUSI
# ==============================================================================

def jalankan_tugas_scraping(kategori_list: List[str], session: Session):
    """
    Fungsi utama untuk menjalankan tugas scraping berdasarkan daftar kategori.
    
    Args:
        kategori_list: List kategori yang akan di-scrape. Gunakan 'all' untuk semua.
        session: Sesi database untuk menyimpan hasil scraping.
    """
    
    # Pemetaan dari nama kategori ke fungsi dan argumennya
    TUGAS_SCRAPING: Dict[str, Callable[..., None]] = {
        "Berita Serta Merta": lambda: jalankan_scrape_berita(
            "https://ppid.bojonegorokab.go.id/category/serta-merta/",
            "Serta Merta",
            session
        ),
        "Covid-19": lambda: jalankan_scrape_berita(
            "https://ppid.bojonegorokab.go.id/category/serta-merta/covid-19/",
            "Covid-19",
            session
        ),
        "Berita Uncategorized": lambda: jalankan_scrape_berita(
            "https://ppid.bojonegorokab.go.id/category/uncategorized/",
            "Uncategorized",
            session
        ),
        "Profil": lambda: jalankan_scrape_profil(
            session
        ),
        "Informasi Dikecualikan": lambda: jalankan_scrape_halaman_statis(
            "https://ppid.bojonegorokab.go.id/informasi-dikecualikan/",
            "Informasi Dikecualikan",
            session
        ),
        "Hak Pemohon Informasi": lambda: jalankan_scrape_halaman_statis(
            "https://ppid.bojonegorokab.go.id/hak-pemohon-informasi/",
            "Hak Pemohon Informasi",
            session
        ),
        "Form Permohonan Informasi": lambda: jalankan_scrape_halaman_statis(
            "https://ppid.bojonegorokab.go.id/form-permohonan/",
            "Form Permohonan Informasi",
            session
        ),
        "Form Keberatan": lambda: jalankan_scrape_halaman_statis(
            "https://ppid.bojonegorokab.go.id/form-keberatan/",
            "Form Keberatan",
            session
        ),
    }

    if "all" in kategori_list:
        print("\n--- MEMULAI SEMUA TUGAS SCRAPING SECARA BERURUTAN ---")
        for nama_tugas, fungsi_tugas in TUGAS_SCRAPING.items():
            print(f"\n>>> Menjalankan tugas: {nama_tugas}")
            fungsi_tugas()
        print("\n--- SEMUA TUGAS SCRAPING TELAH SELESAI ---")
    else:
        for kategori in kategori_list:
            if kategori in TUGAS_SCRAPING:
                print(f"\n>>> Menjalankan tugas untuk kategori: {kategori}")
                TUGAS_SCRAPING[kategori]()
            else:
                print(f"Peringatan: Kategori '{kategori}' tidak dikenal dan akan dilewati.")

if __name__ == '__main__':
    # Contoh cara menjalankan dari command line
    # python scraper_service.py "Covid-19" "Profil"
    import sys
    from app.db.database import get_db
    
    # Ambil argumen dari command line, jika tidak ada, jalankan semua
    kategori_untuk_dijalankan = sys.argv[1:] if len(sys.argv) > 1 else ["all"]
    
    print(f"Akan menjalankan scraping untuk: {kategori_untuk_dijalankan}")
    with Session(engine) as session:
        jalankan_tugas_scraping(kategori_list=kategori_untuk_dijalankan, session=session)