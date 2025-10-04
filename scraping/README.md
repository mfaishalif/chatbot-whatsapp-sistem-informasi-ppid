### **Deskripsi**

*Pull request* ini memperkenalkan sistem *scraping* baru yang terpusat, `scrape-aio.py`, sebagai fitur utama untuk pengumpulan data dari situs web PPID Bojonegoro.

Dibangun dengan fokus pada performa dan kemudahan penggunaan, skrip ini menyediakan solusi tunggal yang efisien untuk mengunduh berbagai jenis konten, mulai dari berita hingga halaman statis. Tujuannya adalah untuk menyediakan alat yang andal dan mudah dikelola sebagai satu-satunya sumber acuan (*single source of truth*) untuk semua kebutuhan *scraping* di masa mendatang.

### **Fitur Utama**

  * **Skrip Tunggal (All-in-One):** Semua kebutuhan *scraping*, mulai dari berita hingga halaman statis, kini ditangani oleh satu skrip utama: `scrape-aio.py`. Pendekatan ini menjamin konsistensi kode dan memudahkan penambahan fitur atau target *scraping* baru di masa mendatang.
  * **Scraping Inkremental yang Cerdas:** *Scraper* berita (`jalankan_scrape_berita`) sekarang dapat memperbarui data yang ada secara cerdas.
      * Skrip akan memuat file JSON yang sudah ada di awal eksekusi.
      * Skrip hanya akan mengambil data artikel baru yang belum ada di dalam file.
      * Untuk efisiensi, proses *scraping* akan berhenti menelusuri halaman (*pagination*) jika menemukan halaman yang berisi artikel yang sudah pernah diambil, dengan asumsi bahwa semua artikel setelahnya juga merupakan data lama.
  * **Menu CLI Interaktif:** Skrip ini dilengkapi dengan menu *command-line* yang mudah digunakan, memungkinkan pengguna untuk memilih kategori atau halaman spesifik yang ingin di-*scrape*, atau menjalankan semua tugas secara berurutan.
  * ***Robustness:*** Skrip ini menyertakan penanganan eror (error handling) yang komprehensif untuk permintaan jaringan (misalnya RequestException) dan masalah saat parsing HTML, sehingga dapat mencegah crash dan memberikan pesan output yang informatif di konsol.
  * **Modularitas Kode:** Logika kode dipecah menjadi fungsi-fungsi yang jelas dengan satu tanggung jawab spesifik (contoh: `dapatkan_jumlah_halaman`, `ekstraksi_info_berita_lengkap`), sehingga membuat kode lebih mudah dibaca, di-*debug*, dan dikembangkan.
  * **Struktur Direktori yang Rapi:** Sebuah direktori utama baru `scraping/` telah dibuat untuk menampung semua file terkait.

### **Cara Menggunakan Scraper Baru**

1.  Pindah ke direktori baru:
    ```bash
    cd scraping/
    ```
2.  Pastikan *library* yang dibutuhkan sudah terinstal:
    ```bash
    pip install requests beautifulsoup4
    ```
3.  Jalankan skrip utama:
    ```bash
    python scrape-aio.py
    ```
4.  Ikuti petunjuk menu yang tampil di layar untuk memilih tugas *scraping*. Hasilnya akan disimpan di dalam direktori `output_json/` yang akan dibuat secara otomatis.

Implementasi baru ini menyediakan fondasi pengumpulan data yang lebih efisien, mudah dipelihara, dan ramah pengguna.