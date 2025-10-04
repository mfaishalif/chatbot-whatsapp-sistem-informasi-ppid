# Skrip Scraping PPID Bojonegoro

Direktori ini berisi skrip `scrape-aio.py`, sebuah alat terpusat untuk mengumpulkan data (scraping) dari situs web PPID Kabupaten Bojonegoro.

Skrip ini dirancang untuk menjadi solusi tunggal yang efisien, mudah digunakan, dan gampang dipelihara untuk semua kebutuhan pengumpulan data dari situs tersebut.

## Fitur Utama

  * **Skrip Tunggal (All-in-One):** Semua kebutuhan *scraping*, mulai dari berita hingga halaman statis, kini ditangani oleh satu skrip utama: `scrape-aio.py`. Pendekatan ini menjamin konsistensi kode dan memudahkan penambahan fitur baru.
  * **Scraping Inkremental yang Cerdas:** Skrip secara otomatis mendeteksi data yang sudah ada dan hanya akan mengambil artikel atau konten baru, sehingga menghemat waktu dan sumber daya.
  * **Menu CLI Interaktif:** Dilengkapi dengan menu *command-line* yang mudah digunakan untuk memilih kategori data yang ingin di-*scrape*.
  * ***Robustness:*** Memiliki penanganan eror yang baik untuk mengatasi masalah koneksi atau perubahan struktur HTML, sehingga tidak mudah gagal saat dijalankan.
  * **Modularitas Kode:** Dibuat dengan fungsi-fungsi yang terpisah dan jelas, membuatnya mudah dibaca, diperbaiki, dan dikembangkan lebih lanjut.

## Struktur Direktori

```
.
├── old scraper/              # Arsip skrip-skrip lama (tidak digunakan lagi)
├── output_json/              # (Dibuat otomatis) Folder untuk menyimpan hasil scraping
└── scrape-aio.py             # Skrip utama yang digunakan untuk scraping
```

## Instalasi

1.  (Opsional tapi direkomendasikan) Buat dan aktifkan *virtual environment* Python.

    ```bash
    python -m venv .venv
    source .venv/bin/activate  # Untuk Linux/macOS
    # .\.venv\Scripts\activate   # Untuk Windows
    ```

2.  Instal dependensi yang dibutuhkan:

    ```bash
    pip install requests beautifulsoup4
    ```

## Cara Penggunaan

1.  Pastikan Anda berada di dalam direktori `scraping`.

2.  Jalankan skrip utama melalui terminal:

    ```bash
    python scrape-aio.py
    ```

3.  Setelah dijalankan, akan muncul menu interaktif. Pilih opsi yang diinginkan dengan mengetikkan nomornya dan menekan **Enter**.

    ```
    === MENU SCRAPER PPID BOJONEGORO ===
    [1] Scrape Berita Serta Merta
    [2] Scrape Berita Covid-19
    [3] Scrape Berita Uncategorized
    [4] Scrape Profil PPID
    [5] Scrape Informasi Dikecualikan
    ...
    [9] JALANKAN SEMUA
    [0] Keluar
    =====================================
    Pilih menu:
    ```

## Output

Hasil proses *scraping* akan disimpan sebagai file `.json` di dalam direktori `output_json/`. Setiap file akan diberi nama sesuai dengan kategori data yang diambil, contohnya `hasil_scraping_berita_serta_merta.json`, `hasil_scraping_profil_ppid.json`, dan seterusnya.