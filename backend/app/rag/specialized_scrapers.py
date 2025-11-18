"""
File: backend/app/rag/specialized_scrapers.py
Deskripsi: Modul untuk memuat dan menjalankan scraper khusus secara dinamis.
"""
import importlib.util
import os
import sys
from typing import List, Dict, Any

# Path ke direktori scraper individual
# Menggunakan path absolut atau relatif dari root project
# __file__ ada di backend/app/rag/specialized_scrapers.py
# Kita perlu naik 4 level untuk mencapai root project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SCRAPER_DIR = os.path.join(BASE_DIR, "scraping", "individual scraper")

# Mapping URL (atau bagian dari URL) ke nama file scraper
# Key: Substring URL yang unik
# Value: Nama file scraper
SCRAPER_MAPPING = {
    "standar-layanan": "scraper_standar_layanan.py",
    "alur-informasi": "scraper_alur_informasi.py",
    "maklumat-pelayanan": "scraper_maklumat_pelayanan.py",
    "alur-keberatan": "scraper_alur_keberatan.py",
    "survei-kepuasan-masyarakat": "scraper_survei_kepuasan.py",
    "desk-layanan": "scraper_desk_layanan.py",
    "data-pemohon-informasi": "scraper_data_pemohon.py",
    "aset-ppid": "scraper_aset_ppid.py",
    "laporan-keuangan": "scraper_laporan_keuangan.py",
    "dip-bojonegoro": "scraper_daftar-informasi-publik.py",
    "laporan/": "scraper_laporan_ppid.py",
    "layanan-perizinan": "scraper_layanan_perizinan.py",
    "laporan-harta-kekayaan-pejabat": "scraper_lhkp.py",
    "panduan-layanan-ppid": "scraper_panduan_layanan.py",
    "regulasi": "scraper_regulasi.py",
    "rencana-umum-pengadaan-rup": "scraper_rup.py",
    "sk-ppid": "scraper_sk_ppid.py",
    "transparansi-anggaran": "scraper_transparansi.py",
    "video-profil": "scraper_video_profil.py",
}

def load_scraper_module(filename: str):
    """
    Memuat modul scraper secara dinamis dari file.
    """
    file_path = os.path.join(SCRAPER_DIR, filename)
    if not os.path.exists(file_path):
        print(f"[!] File scraper tidak ditemukan: {file_path}")
        return None

    try:
        module_name = filename.replace(".py", "")
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            return module
    except Exception as e:
        print(f"[!] Gagal memuat modul {filename}: {e}")
        return None
    return None

def run_specialized_scraper(url: str) -> List[Dict[str, Any]]:
    """
    Menjalankan scraper khusus berdasarkan URL target.
    """
    print(f"[*] Mencari scraper khusus untuk URL: {url}")
    
    selected_scraper_file = None
    for key, filename in SCRAPER_MAPPING.items():
        if key in url:
            selected_scraper_file = filename
            break
    
    if not selected_scraper_file:
        print(f"[!] Tidak ada scraper khusus yang cocok untuk URL ini.")
        return []

    print(f"[*] Menggunakan scraper: {selected_scraper_file}")
    module = load_scraper_module(selected_scraper_file)
    
    if module and hasattr(module, 'scrape'):
        try:
            results = module.scrape(url)
            print(f"[*] Berhasil scraping {len(results)} item dari scraper khusus.")
            return results
        except Exception as e:
            print(f"[!] Error saat menjalankan scrape(): {e}")
            return []
    else:
        print(f"[!] Modul tidak valid atau tidak memiliki fungsi scrape().")
        return []
