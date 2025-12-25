"""
File: backend/app/rag/scraper_service.py
Deskripsi: Layanan utama untuk scraping konten dari berbagai sumber.
"""
import requests
from bs4 import BeautifulSoup
import time
import os
import re
import ollama
from datetime import datetime
from typing import List, Dict, Any
from sqlmodel import Session, select
from app.crud.content_items import get_or_create_content_item, create_text_content, parse_scraper_json_to_db
from app.models.content_items import ContentItem
from app.crud.scraping_target import get_all_scraping_targets
from app.models.scraping import ScrapingTarget
from app.rag.specialized_scrapers import run_specialized_scraper

# --- TARGET HARDCODED ---
HARDCODED_TARGETS = [
    # --- BERITA ---
    {"url": "https://ppid.bojonegorokab.go.id/category/serta-merta/", "type": "dinamis", "category": "Serta Merta"},
    {"url": "https://ppid.bojonegorokab.go.id/category/serta-merta/covid-19/", "type": "dinamis", "category": "Covid-19"},
    {"url": "https://ppid.bojonegorokab.go.id/category/uncategorized/", "type": "dinamis", "category": "Uncategorized"},
    
    # --- HALAMAN STATIS ---
    {"url": "https://ppid.bojonegorokab.go.id/informasi-dikecualikan/", "type": "statis", "category": "Informasi Dikecualikan"},
    {"url": "https://ppid.bojonegorokab.go.id/hak-pemohon-informasi/", "type": "statis", "category": "Hak Pemohon Informasi"},
    {"url": "https://ppid.bojonegorokab.go.id/form-permohonan/", "type": "statis", "category": "Form Permohonan Informasi"},
    {"url": "https://ppid.bojonegorokab.go.id/form-keberatan/", "type": "statis", "category": "Form Keberatan"},
    
    # --- PROFIL PPID (Statis & Khusus) ---
    {"url": "https://ppid.bojonegorokab.go.id/profil-ppid/", "type": "statis", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/lambang-daerah/", "type": "statis", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/visi-misi/", "type": "statis", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/struktur/", "type": "statis", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/tugas-fungsi/", "type": "statis", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/bagan/", "type": "statis", "category": "Profil PPID"},
    
    # --- LAYANAN & INFORMASI KHUSUS (Specialized Scrapers) ---
    {"url": "https://ppid.bojonegorokab.go.id/video-profil/", "type": "khusus", "category": "Profil PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/sk-ppid-2025/", "type": "khusus", "category": "SK PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/aset-ppid/", "type": "khusus", "category": "Aset PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/laporan-harta-kekayaan-pejabat/", "type": "khusus", "category": "LHKPN"},
    {"url": "https://ppid.bojonegorokab.go.id/standar-layanan/", "type": "khusus", "category": "Standar Layanan"},
    {"url": "https://ppid.bojonegorokab.go.id/alur-informasi/", "type": "khusus", "category": "Alur Informasi"},
    {"url": "https://ppid.bojonegorokab.go.id/maklumat-pelayanan/", "type": "khusus", "category": "Maklumat Pelayanan"},
    {"url": "https://ppid.bojonegorokab.go.id/alur-keberatan/", "type": "khusus", "category": "Alur Keberatan"},
    {"url": "https://ppid.bojonegorokab.go.id/survei-kepuasan-masyarakat/", "type": "khusus", "category": "Survei Kepuasan"},
    {"url": "https://ppid.bojonegorokab.go.id/desk-layanan/", "type": "khusus", "category": "Desk Layanan"},
    {"url": "https://ppid.bojonegorokab.go.id/data-pemohon-informasi/", "type": "khusus", "category": "Data Pemohon"},
    {"url": "https://ppid.bojonegorokab.go.id/laporan-keuangan/", "type": "khusus", "category": "Laporan Keuangan"},
    {"url": "https://ppid.bojonegorokab.go.id/dip-bojonegoro/", "type": "khusus", "category": "Daftar Informasi Publik"},
    {"url": "https://ppid.bojonegorokab.go.id/laporan/", "type": "khusus", "category": "Laporan PPID"},
    {"url": "https://ppid.bojonegorokab.go.id/layanan-perizinan/", "type": "khusus", "category": "Layanan Perizinan"},
    {"url": "https://ppid.bojonegorokab.go.id/panduan-layanan-ppid/", "type": "khusus", "category": "Panduan Layanan"},
    {"url": "https://ppid.bojonegorokab.go.id/regulasi/", "type": "khusus", "category": "Regulasi"},
    {"url": "https://ppid.bojonegorokab.go.id/rencana-umum-pengadaan-rup/", "type": "khusus", "category": "RUP"},
    {"url": "https://ppid.bojonegorokab.go.id/transparansi-anggaran/", "type": "khusus", "category": "Transparansi Anggaran"},
]

def initialize_scraping_targets(session: Session):
    """
    Menginisialisasi target scraping hardcoded ke database jika belum ada.
    """
    print("--- Memeriksa dan Menginisialisasi Target Scraping Hardcoded ---")
    added_count = 0
    for target in HARDCODED_TARGETS:
        # Cek apakah target sudah ada
        existing_target = session.exec(
            select(ScrapingTarget).where(ScrapingTarget.url == target["url"])
        ).first()
        
        if not existing_target:
            new_target = ScrapingTarget(
                url=target["url"],
                type=target["type"],
                category=target["category"],
                description=f"Target otomatis: {target['category']}",
                schedule="daily" # Jadwal default
            )
            session.add(new_target)
            added_count += 1
            print(f"  [+] Menambahkan target baru: {target['url']} ({target['category']})")
    
    if added_count > 0:
        session.commit()
        print(f"--- Selesai. {added_count} target baru ditambahkan. ---")
    else:
        print("--- Semua target hardcoded sudah ada. Tidak ada perubahan. ---")


# ==============================================================================
# KONFIGURASI AI
# ==============================================================================
OLLAMA_MODEL = "qwen2.5vl:3b"

import io
from PIL import Image

def get_ollama_description(image_bytes: bytes) -> str:
    """Mengirim gambar ke Ollama Local (Qwen2.5-VL) untuk dideskripsikan with robust preprocessing."""
    print(f"      ...Mengirim gambar ke Ollama ({OLLAMA_MODEL})...")
    try:
        # 1. Validasi & Preprocessing Gambar dengan PIL
        try:
            image = Image.open(io.BytesIO(image_bytes))
            
            # Konversi ke RGB (menangani RGBA, P, dll)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize jika terlalu besar (Max 1024x1024) untuk performa
            max_size = (1024, 1024)
            if image.width > max_size[0] or image.height > max_size[1]:
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
                
            # Simpan ke BytesIO sebagai JPEG
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='JPEG', quality=85)
            processed_image_bytes = img_byte_arr.getvalue()
            
        except Exception as img_err:
            print(f"      [!] Skip: Gambar rusak atau format tidak didukung PIL: {img_err}")
            return ""

        prompt = """
        Peran: Kamu adalah mesin ekstraksi data otomatis (OCR & Scene Description).
        Tugas: Analisa gambar ini.
        
        Instruksi Penting:
        1. JANGAN gunakan kata pengantar seperti "Baik", "Tentu", "Berikut adalah", atau "Hasil analisis".
        2. LANGSUNG berikan poin-poin informasi.
        
        Isi Analisis:
        1. Jika foto ruangan: Deskripsikan fasilitas fisik (meja, kursi, alat bantu disabilitas).
        2. Jika foto dokumen/buku: Tulis ulang teks yang terbaca (OCR) apa adanya.
        3. Jika foto aksesibilitas: Jelaskan fungsinya.
        
        Jawab dalam Bahasa Indonesia formal.
        """

        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            images=[processed_image_bytes] # Gunakan gambar yang sudah diproses
        )
        
        text_result = response['response'].strip()
        
        # Pembersihan regex
        clean_result = re.sub(r'^(Baik|Tentu|Berikut|Halo|Hai|Oke).*?:\s*', '', text_result, flags=re.IGNORECASE | re.DOTALL).strip()
        
        return clean_result

    except Exception as e:
        print(f"      [!] Gagal analisa AI Local (General Error): {str(e)}")
        return ""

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
    """Mengekstrak semua metadata relevan dari halaman berita, termasuk deskripsi gambar."""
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

        konten_text = ""
        search_area = article_container.find('div', class_='entry-content') or article_container
        paragraphs = search_area.find_all('p')
        if paragraphs:
            konten_text = '\n\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        # --- PEMROSESAN GAMBAR ---
        image_descriptions = []
        images = search_area.find_all('img')
        for img in images:
            src = img.get('src')
            if not src or not src.startswith('http'): continue
            if "logo" in src.lower() or "icon" in src.lower(): continue

            print(f"    -> Menemukan gambar: {src.split('/')[-1]}")
            try:
                img_resp = requests.get(src, headers=headers, timeout=10)
                if img_resp.status_code == 200:
                    desc = get_ollama_description(img_resp.content)
                    if desc:
                        image_descriptions.append(f"[Deskripsi Gambar ({src}): {desc}]")
            except Exception as e:
                print(f"    -> Gagal memproses gambar {src}: {e}")

        full_content = konten_text
        if image_descriptions:
            full_content += "\n\n--- INFORMASI VISUAL ---\n" + "\n".join(image_descriptions)

        if not full_content:
            print(f"  -> Peringatan: Konten tidak dapat diekstrak dari {article_url}")
            full_content = "Konten tidak dapat diekstrak"
            
        published_date = None
        if published_date_str:
            try:
                published_date = datetime.fromisoformat(published_date_str.replace('Z', '+00:00'))
            except ValueError:
                pass 

        return {
            "judul": judul, 
            "konten": full_content, 
            "sumber_url": article_url,
            "published_date": published_date, 
            "author": author, 
            "tags": tags,
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping artikel {article_url}: {e}")
        return None

def ekstrak_info_halaman_statis(url: str) -> Dict[str, Any] | None:
    """Mengekstrak konten bersih dari halaman statis (non-berita), termasuk deskripsi gambar."""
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
        judul = title_element.get_text(strip=True) if title_element else "Judul tidak ditemukan"
        if title_element: title_element.decompose()
        
        konten_text = content_div.get_text(separator='\n', strip=True)

        # --- PEMROSESAN GAMBAR ---
        image_descriptions = []
        images = content_div.find_all('img')
        for img in images:
            src = img.get('src')
            if not src or not src.startswith('http'): continue
            if "logo" in src.lower() or "icon" in src.lower(): continue

            print(f"    -> Menemukan gambar: {src.split('/')[-1]}")
            try:
                img_resp = requests.get(src, headers=headers, timeout=10)
                if img_resp.status_code == 200:
                    desc = get_ollama_description(img_resp.content)
                    if desc:
                        image_descriptions.append(f"[Deskripsi Gambar ({src}): {desc}]")
            except Exception as e:
                print(f"    -> Gagal memproses gambar {src}: {e}")

        full_content = konten_text
        if image_descriptions:
            full_content += "\n\n--- INFORMASI VISUAL ---\n" + "\n".join(image_descriptions)
        
        return {
            'judul': judul, 
            'konten': full_content,
            'sumber_url': url, 
        }
    except requests.exceptions.RequestException as e:
        print(f"  -> Gagal scraping halaman {url}: {e}")
        return None

# ==============================================================================
# FUNGSI-FUNGSI PEMBUNGKUS UNTUK SETIAP TUGAS
# ==============================================================================

def jalankan_scrape_dinamis(base_url: str, session: Session):
    """Fungsi generik untuk scraping halaman dinamis dengan logika pembaruan cerdas."""
    print(f"\nMemulai scraping untuk halaman dinamis: {base_url}...")
    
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
                # 1. Buat/Dapatkan ContentItem
                content_item = get_or_create_content_item(
                    session=session,
                    source_url=hasil_scrape.get("sumber_url", ""),
                    category="Berita",
                    scraper_type="dinamis"
                )
                
                # 2. Buat TextContent
                # Konversi daftar tag ke string jika diperlukan, atau biarkan sebagai daftar jika model mendukungnya (model memiliki tags: str)
                tags_list = hasil_scrape.get("tags", [])
                tags_str = ",".join(tags_list) if isinstance(tags_list, list) else str(tags_list)
                
                create_text_content(
                    session=session,
                    content_item=content_item,
                    title=hasil_scrape.get("judul", ""),
                    content=hasil_scrape.get("konten", ""),
                    author=hasil_scrape.get("author"),
                    published_date=hasil_scrape.get("published_date"),
                    tags=tags_str
                )
                scraped_count += 1
            time.sleep(1)
    
    print(f"\n--- Scraping Halaman Dinamis Selesai. Total {scraped_count} item diproses. ---")

def jalankan_scrape_statis(url: str, session: Session):
    """Fungsi generik untuk scraping satu halaman statis."""
    print(f"\nMemulai scraping untuk halaman statis: {url}...")
    hasil = ekstrak_info_halaman_statis(url)
    if hasil:
        # 1. Buat/Dapatkan ContentItem
        content_item = get_or_create_content_item(
            session=session,
            source_url=hasil.get("sumber_url", ""),
            category="Statis",
            scraper_type="statis"
        )
        
        # 2. Buat TextContent
        create_text_content(
            session=session,
            content_item=content_item,
            title=hasil.get("judul", ""),
            content=hasil.get("konten", "")
        )
        print(f"--- Scraping Halaman Statis Selesai. 1 item diproses. ---")
    else:
        print(f"--- Scraping Halaman Statis Selesai. Tidak ada item diproses. ---")

def jalankan_scrape_khusus(url: str, session: Session):
    """Fungsi untuk menjalankan scraper khusus (Ollama-based)."""
    print(f"\nMemulai scraping khusus untuk: {url}...")
    results = run_specialized_scraper(url)
    
    if not results:
        print("--- Scraping Khusus Selesai. Tidak ada data yang dihasilkan. ---")
        return

    count = parse_scraper_json_to_db(session, results, url, "khusus")
    
    print(f"--- Scraping Khusus Selesai. {count} item diproses. ---")
    return count

# ==============================================================================
# ENTRY POINT UNTUK EKSEKUSI
# ==============================================================================

def jalankan_tugas_scraping(session: Session, target_ids: List[int] = None):
    """
    Fungsi utama untuk menjalankan tugas scraping berdasarkan daftar target dari database.
    
    Args:
        session: Sesi database untuk menyimpan hasil scraping.
        target_ids: Daftar ID target opsional untuk dijalankan. Jika None, jalankan semua target.
    """
    
    try:
        # Inisialisasi target hardcoded terlebih dahulu
        initialize_scraping_targets(session)
        
        targets = get_all_scraping_targets(session)
        if not targets:
            print("Tidak ada target scraping ditemukan di database.")
            return

        # Filter berdasarkan target_ids jika disediakan
        if target_ids:
            targets = [t for t in targets if t.id in target_ids]
            if not targets:
                print(f"Tidak ada target ditemukan untuk IDs: {target_ids}")
                return

        print(f"\n--- MEMULAI SEMUA TUGAS SCRAPING DARI {len(targets)} TARGET ---")
        for target in targets:
            print(f"\n>>> Menjalankan tugas untuk target: {target.url} (tipe: {target.type})")
            if target.type == "dinamis":
                jalankan_scrape_dinamis(target.url, session)
            elif target.type == "statis":
                jalankan_scrape_statis(target.url, session)
            elif target.type == "khusus":
                jalankan_scrape_khusus(target.url, session)
            else:
                print(f"Peringatan: Tipe target '{target.type}' tidak dikenal dan akan dilewati.")
        print("\n--- SEMUA TUGAS SCRAPING TELAH SELESAI ---")
    except Exception as e:
        print(f"Terjadi kesalahan fatal saat menjalankan tugas scraping: {e}")

if __name__ == '__main__':
    # Contoh cara menjalankan dari command line
    # python scraper_service.py
    from app.db.database import get_db
    
    with next(get_db()) as session:
        jalankan_tugas_scraping(session=session)