# Skenario Video Demo Proyek Chatbot PPID

**Total Durasi Estimasi:** 4-5 Menit
**Tujuan:** Mendemonstrasikan instalasi dari nol (scratch) hingga pembuktian fitur unggulan.
**Pembagian Tugas:**
1.  **Faishal (Ketua):** Scene 1 (Meta Setup) & Scene 10 (Penutup).
2.  **Austhey:** Scene 2 (Git/Env) & Scene 3 (Docker).
3.  **Arditya:** Scene 4 (DB Migration) & Scene 5 (Admin Scraping).ac 
4.  **Raihan:** Scene 6 (Chatbot RAG) & Scene 7 (Chatbot Registrasi).
5.  **Usman:** Scene 8 (Web Form) & Scene 9 (Admin Action).

---

## 🎬 Bagian 1: Persiapan & Instalasi (1 Menit)
### 👤 PIC: Muhammad Faishal Ishlahuddin Fikri

**Scene 1: Persiapan Platform Meta (Developer Account)**
*   **Visual:** Browser buka `developers.facebook.com`.
*   **Aksi:**
    1.  **Buat App Baru:**
        *   Klik "My Apps" -> "Create App".
        *   Pilih "Business" -> Next.
        *   Isi nama aplikasi (misal: "PPID Chatbot").
    2.  **Setup WhatsApp Product:**
        *   Scroll ke bawah, cari "WhatsApp" -> Klik "Set up".
    3.  **Setup Test Number (Penting):**
        *   Masuk menu **WhatsApp > Getting Started**.
        *   Lihat "Test Phone Number" (otomatis disediakan Meta).
        *   Tambahkan nomor HP Anda sendiri di bagian "Recipient Number" agar bisa menerima pesan saat testing.
    4.  **Dapatkan Kredensial API:**
        *   Di halaman yang sama (**API Setup**).
        *   Copy **Temporary Access Token** (Berlaku 24 jam).
        *   Copy **Phone Number ID**.
        *   Simpan kedua nilai ini untuk dimasukkan ke file `.env`.
    5.  **Konfigurasi Webhook (Opsional di Awal):**
        *   Masuk menu **Configuration**.
        *   Klik "Edit" pada Webhook.
        *   Jelaskan bahwa `Callback URL` akan diisi domain publik (atau Tunnel Ngrok) dan `Verify Token` kita tentukan sendiri.
*   **Narasi (Voiceover):**
    "Sebelum masuk ke kode, langkah krusial adalah menyiapkan 'rumah' bagi chatbot kita di platform Meta Developer.
    
    Pertama, buat aplikasi bisnis baru dan tambahkan produk WhatsApp.
    
    Yang sering terlewat: **Tambahkan nomor HP Anda sebagai Recipient** di menu 'Getting Started'. Tanpa ini, pesan test tidak akan masuk.
    
    Selanjutnya, Meta menyediakan dua "kunci emas": **Temporary Access Token** dan **Phone Number ID**. Salin dan amankan kedua kredensial ini, karena sifatnya sensitif dan wajib ada di konfigurasi server kita nanti."

### 👤 PIC: Austhey Nikolaus Kris Prafena

**Scene 2: Clone Repository & Konfigurasi Env**
*   **Visual:** Terminal kosong.
*   **Aksi:**
    ```bash
    # 1. Clone repository
    git clone https://github.com/AgileSoftDev-2025/chatbot-whatsapp-ppid.git
    cd chatbot-whatsapp-ppid
    
    # 2. Setup Environment Variables
    cp .env.prod.example .env.prod
    nano .env.prod
    # (Opsional) Tunjukkan isi file - namun di video ini kita gunakan default example
    ```
*   **Narasi (Voiceover):**
    "Assalamualaikum... (Intro sama).
    
    Setelah masuk ke direktori proyek, langkah krusial adalah konfigurasi environment. Kita duplikasi file `.env.prod.example` menjadi `.env.prod`.
    
    Di file ini terdapat beberapa konfigurasi penting:
    1.  **DATABASE**: Username dan password untuk PostgreSQL yang menyimpan data regulasi.
    2.  **AI/LLM**: Menentukan model yang dipakai, di sini kita pakai `llama3.2` untuk otak chatbot dan `bge-m3` untuk pemahaman semantik.
    3.  **WHATSAPP API**: Token akses dari Meta Developer agar chatbot bisa terhubung ke nomor WhatsApp.
    
    Pastikan semua variabel ini diisi sesuai kredensial Anda sebelum lanjut ke tahap deployment."

**Scene 3: Menjalankan Aplikasi dengan Docker**
*   **Visual:** Terminal.
*   **Aksi:**
    ```bash
    # Menjalankan seluruh stack dengan file env spesifik
    docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --build
    ```
*   **Narasi (Voiceover):**
    "Selanjutnya, kita jalankan sistem menggunakan Docker Compose. Perhatikan bahwa kita menggunakan flag `--env-file .env.prod` untuk memuat konfigurasi produksi yang baru saja kita buat.
    
    Perintah ini akan membangun seluruh layanan secara terisolasi namun saling terhubung, mulai dari Database, Backend API, hingga layanan AI Ollam."

---

## 🎬 Bagian 2: Setup Awal & Ingest Data (1.5 Menit)
### 👤 PIC: Arditya Putra Sembodo

**Scene 4: Migrasi Database & Verifikasi Model AI**
*   **Visual:** Terminal (Split screen jika memungkinkan).
*   **Aksi:**
    ```bash
    # 1. Migrasi Database Schema (Manual Step)
    # Kita perlu menjalankan migrasi sekali saat inisialisasi
    docker exec -it chatbot-backend alembic upgrade head
    
    # 2. Verifikasi Model Embedding (Automated)
    # Model pull sudah di-handle otomatis oleh service 'ollama-init'
    # Kita hanya perlu cek logs apakah sudah selesai:
    docker logs chatbot-whatsapp-ppid-ollama-init-1
    ```
*   **Narasi (Voiceover):**
    "Setelah container berjalan, tahap selanjutnya adalah inisialisasi. Kami menjalankan migrasi database secara manual untuk memastikan struktur tabel terbentuk dengan sempurna melalui perintah `alembic upgrade`.
    
    Sementara itu, untuk model kecerdasan buatan, sistem kami dilengkapi dengan service otomasi `ollama-init`. Service ini akan mengunduh model embedding BGE-M3 dan model LLM yang dibutuhkan di latar belakang, tanpa perlu intervensi manual. Kita cukup memantau log untuk memastikan semua model telah siap."

**Scene 5: Dashboard Admin & Populate Data**
*   **Visual:** Browser buka `http://localhost:3000`. Login Admin.
*   **Aksi:**
    1.  Tunjukkan bahwa menu **Kelola Informasi** awalnya kosong (atau data masih sedikit).
    2.  Masuk ke menu **Kelola Scraping**: 
        *   Pilih target (url target scraping).
        *   Klik tombol "Jalankan Terpilih".
        *   Tunggu notifikasi "Scraping Selesai".
    3.  Kembali ke **Kelola Informasi** untuk membuktikan data sudah masuk secara otomatis.
*   **Narasi (Voiceover):**
    "Sekarang mari kita masuk ke Dashboard Admin. Salah satu tantangan utama dalam chatbot pemerintahan adalah *updating* data regulasi yang memakan waktu.
    
    Di sini, kami menghadirkan solusi **Auto-Scraping**. Admin tidak perlu menginput data satu per satu. Cukup pilih target website resmi PPID, dan klik 'Jalankan'.
    
    Sistem secara cerdas akan merayapi website, mengunduh dokumen regulasi terbaru, mengekstrak isinya, dan menyimpannya ke *Knowledge Base*. Data ini langsung diubah menjadi vector agar bisa dipahami oleh AI. Bisa dilihat, data regulasi kini sudah tersedia dan siap dilayani oleh Chatbot."

---

## 🎬 Bagian 3: Demo Fitur Utama (2 Menit)
### 👤 PIC: Muhammad Raihan Arsy Adiphda

> **🎭 Persona Demo:**
> *   **Nama:** Budi Santoso (Mahasiswa Tingkat Akhir).
> *   **Kebutuhan:** Sedang menyusun skripsi, butuh data cepat dan ringkas.
> *   **Karakter:** Tech-savvy, lebih suka chat daripada buka web.

**Scene 6: Chatbot WhatsApp (RAG - Tanya Jawab Cerdas)**
*   **Visual:** Aplikasi WhatsApp / Web WA.
*   **Aksi:**
    1.  Kirim pesan: *"Apa tugas dan kewenangan PPID?"*
    2.  Kirim pesan: *"Siapa nama atasan PPID Utama?"*
    3.  Kirim pesan di luar konteks: *"Rekomendasi cafe hits di Bojonegoro"* (Pastikan bot menolak).
*   **Narasi (Voiceover):**
    "Budi, seorang mahasiswa, membutuhkan referensi untuk skripsinya.
    
    Saat Budi bertanya 'Apa tugas PPID?', sistem RAG langsung menjawab dari Perbup No. 22 Tahun 2018. Chatbot juga cerdas menyaring pertanyaan relevan. Jika Budi bertanya soal 'cafe hits', bot akan menolak dengan sopan, menjaga profesionalitas layanan publik."

**Scene 7: Registrasi Permohonan Interaktif (Chatbot)**
*   **Visual:** Aplikasi WhatsApp / Web WA.
*   **Aksi (Gunakan data berikut):**
    1.  User chat: *"Daftar permohonan"*
    2.  Bot: *"Nama lengkap?"* -> Ketik: **Budi Santoso**
    3.  Bot: *"NIK?"* -> Ketik: **3522102005990001**
    4.  Bot: *"Email?"* -> Ketik: **budi.s@email.com**
    5.  Bot: *"Informasi yang dibutuhkan?"* -> Ketik: **Data Realisasi Anggaran Bansos 2024**
    6.  Bot: *"Tujuan?"* -> Ketik: **Penelitian Skripsi**
    7.  Bot: *"Cara Memperoleh?"* -> Pilih: **Salinan**
    8.  Bot: *"Cara Kirim?"* -> Pilih: **Email**
    9.  Bot request KTP -> Upload gambar KTP dummy.
    10. Bot memberikan **Nomor Tiket**.
*   **Narasi (Voiceover):**
    "Budi memutuskan untuk meminta data lengkap. Tanpa perlu login ke website, ia memulai proses registrasi langsung di WA.
    
    Chatbot memandu Budi langkah demi langkah. Input NIK, kebutuhan data 'Anggaran Bansos', hingga upload KTP dilakukan tanpa keluar dari aplikasi. Dalam waktu kurang dari 2 menit, Budi sudah mengantongi Nomor Tiket resmi."

### 👤 PIC: Usman

> **🎭 Persona Demo:**
> *   **Nama:** Siti Aminah (Perwakilan LSM Lingkungan).
> *   **Kebutuhan:** Laporan AMDAL Pabrik Pupuk.
> *   **Karakter:** Formal, detail, menyimpan arsip digital di laptop.

**Scene 8: Permohonan via Web Form (Alternatif)**
*   **Visual:** Browser buka halaman Formulir Online (Link dari bot).
*   **Aksi (Gunakan data berikut):**
    1.  **Nama:** Siti Aminah
    2.  **NIK:** 3522106008880002
    3.  **No HP:** 08123456789 (Nomor WA aktif untuk demo notifikasi)
    4.  **Rincian Informasi:** Dokumen AMDAL Pembangunan Pabrik Pupuk di Kec. Kalitidu
    5.  **Tujuan:** Pengawasan Swadaya Masyarakat
    6.  **Cara Memperoleh:** Melihat/Membaca
    7.  **Upload:** KTP & Surat Pengantar LSM (Dummy PDF).
    8.  **Submit** -> Catat Nomor Tiket.
*   **Narasi (Voiceover):**
    "Di sisi lain, ada Ibu Siti dari LSM yang membutuhkan pengajuan dokumen legal secara formal. Ia menggunakan Web Form di laptopnya.
    
    Formulir ini memfasilitasi upload berkas pendukung dalam ukuran besar dan pengisian data yang lebih terstruktur. Setelah Ibu Siti klik kirim, data ini langsung terintegrasi ke sistem yang sama dengan WhatsApp tadi."

**Scene 9: Dashboard Admin - Tindak Lanjut**
*   **Visual:** Dashboard Admin > Menu **Antrian Permohonan**.
*   **Aksi:**
    1.  Tunjukkan ada 2 permohonan masuk:
        *   **Budi (via WA):** Bansos.
        *   **Siti (via Web):** AMDAL.
    2.  Klik **Detail** pada permohonan Budi (atau yang termudah).
    3.  Ubah status menjadi **Diterima**.
    4.  Simpan.
    5.  **(PENTING) Tampilkan layar HP:** Notifikasi WA masuk ke HP Budi: *"Status permohonan Anda: DITERIMA"*.
*   **Narasi (Voiceover):**
    "Admin Login. Lihatlah, antrian permohonan terpusat rapi. Permohonan Budi dari WA dan Ibu Siti dari Web ada di satu tabel.
    
    Admin memproses permohonan Budi. Verifikasi berkas... oke. Ubah status jadi 'Diterima'. Simpan.
    
    Perhatikan layar HP di sebelah kanan. *Ping!* Budi langsung menerima notifikasi WhatsApp detik itu juga. Transparansi dan kecepatan layanan inilah nilai jual utama sistem kami."

---

## 🎬 Bagian 4: Penutup (0.5 Menit)
### 👤 PIC: Muhammad Faishal Ishlahuddin Fikri

**Scene 10: Penutup & Evaluasi**
*   **Visual:** Tampilkan Chart Akurasi (`artefak/figures/accuracy_chart.png`) atau wajah presenter.
*   **Narasi (Voiceover):**
    "Sebagai penutup, berdasarkan pengujian kami terhadap 20 sampel pertanyaan regulasi, sistem ini mencapai tingkat akurasi 90% dalam memberikan informasi yang relevan.
    
    Demikian demo dari proyek Chatbot PPID berbasis AI ini. Kami berharap solusi ini dapat meningkatkan aksesibilitas dan transparansi informasi publik di Bojonegoro. Terima kasih. Wassalamualaikum warahmatullahi wabarakatuh."

---

## 📝 Tips Teknis Rekaman
1.  **Terminal Font:** Gunakan font size minimal 14-16 px di terminal agar terbaca jelas di video.
2.  **Jeda Bicara:** Beri jeda 1-2 detik setelah setiap kalimat agar mudah dipotong/edit jika ada kesalahan.
3.  **Mouse Movement:** Gerakkan mouse secara perlahan dan terarah, hindari gerakan mouse yang *shaking* atau terlalu cepat.
