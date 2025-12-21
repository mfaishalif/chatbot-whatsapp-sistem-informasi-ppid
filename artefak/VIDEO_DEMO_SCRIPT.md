# Skenario Video Demo Proyek Chatbot PPID

**Total Durasi Estimasi:** 4-5 Menit
**Tujuan:** Mendemonstrasikan instalasi dari nol (scratch) hingga pembuktian fitur unggulan.
**Pembagian Tugas:**
1.  **Faishal (Ketua):** Scene 1 (Meta Setup) & Scene 10 (Penutup).
2.  **Austhey:** Scene 2 (Git/Env) & Scene 3 (Docker).
3.  **Arditya:** Scene 4 (DB Migration) & Scene 5 (Admin Scraping).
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
    3.  **Dapatkan Kredensial:**
        *   Di menu sidebar: **API Setup**.
        *   Copy **Temporary Access Token**.
        *   Copy **Phone Number ID**.
    4.  **Konfigurasi Webhook (Opsional):**
        *   Tunjukkan menu **Configuration**.
        *   Jelaskan bahwa `Verify Token` nanti kita set sendiri.
*   **Narasi (Voiceover):**
    "Sebelum masuk ke kode, langkah pertama adalah menyiapkan 'rumah' bagi chatbot kita di platform Meta.
    
    Buka `developers.facebook.com` dan buat aplikasi tipe bisnis baru. Setelah itu, tambahkan produk WhatsApp.
    
    Di halaman **API Setup**, Meta memberikan kita dua kunci penting: `Access Token` dan `Phone Number ID`. Kredensial inilah yang nanti akan menjadi jembatan antara kode Python kita dengan server WhatsApp. Simpan kedua nilai ini untuk tahap konfigurasi selanjutnya."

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

**Scene 6: Chatbot WhatsApp (RAG - Tanya Jawab Cerdas)**
*   **Visual:** Aplikasi WhatsApp / Web WA.
*   **Aksi:**
    1.  Kirim pesan: *"Apa visi dan misi PPID?"*
    2.  Kirim pesan: *"Siapa Ketua PPID saat ini?"*
    3.  Kirim pesan di luar konteks: *"Resep nasi goreng enaknya gimana?"* (Pastikan bot menolak).
*   **Narasi (Voiceover):**
    "Masuk ke fitur inti: Chatbot WhatsApp.
    
    Ketika warga bertanya, misalnya 'Apa visi misi PPID?', sistem RAG (*Retrieval-Augmented Generation*) akan bekerja. Chatbot mencari dokumen relevan yang tadi kita *scrape*, lalu menyusun jawaban yang akurat, lengkap dengan sumber referensinya.
    
    Bahkan untuk pertanyaan spesifik seperti 'Siapa Ketua PPID?', chatbot mampu mengekstrak nama pejabat yang tepat dari dokumen SK atau LHKPN. Namun, jika ditanya hal di luar konteks pemerintahan, seperti 'resep masakan', chatbot akan menolak dengan sopan untuk menjaga integritas layanan."

**Scene 7: Registrasi Permohonan Interaktif (Chatbot)**
*   **Visual:** Aplikasi WhatsApp / Web WA.
*   **Aksi:**
    1.  User chat: *"Daftar permohonan"*
    2.  Bot: *"Boleh tau nama lengkap kamu?"* -> User isi Nama.
    3.  Bot: *"Ketik NIK kamu"* -> User isi NIK.
    4.  (Percepat visual) Isi Kontak & Rincian Informasi.
    5.  Bot request upload KTP -> User upload gambar.
    6.  Bot memberikan **Nomor Tiket**.
*   **Narasi (Voiceover):**
    "Selain tanya jawab, kami menyadari bahwa warga butuh kemudahan administrasi.
    
    Lihat bagaimana warga bisa mengajukan permohonan informasi resmi **langsung dari chat**. Chatbot memandu satu per satu: mulai dari minta nama, NIK, hingga rincian informasi.
    
    Interaksi ini terasa natural seperti mengobrol dengan petugas asli. Warga bahkan bisa mengupload foto KTP langsung di sini. Setelah selesai, sistem otomatis menerbitkan **Nomor Tiket** pelacakan. Tanpa perlu install aplikasi tambahan, semua selesai di WhatsApp."

### 👤 PIC: Usman

**Scene 8: Permohonan via Web Form (Alternatif)**
*   **Visual:** Browser buka halaman Formulir Online (Link dari bot).
*   **Aksi:**
    1.  Isi formulir simulasi (Nama, NIK, Rincian Informasi).
    2.  Upload file dummy (KTP/Surat Pengantar).
    3.  Submit -> Muncul **Nomor Tiket**.
*   **Narasi (Voiceover):**
    "Bagi warga yang lebih nyaman menggunakan komputer, kami juga menyediakan Formulir Online yang terintegrasi penuh.
    
    Formulir ini memiliki validasi lengkap. Warga bisa melampirkan berkas pendukung dengan mudah. Data yang masuk dari Web maupun WhatsApp akan bermuara di satu database pusat yang sama, memastikan tidak ada permohonan yang tercecer."

**Scene 9: Dashboard Admin - Tindak Lanjut**
*   **Visual:** Dashboard Admin > Menu **Antrian Permohonan**.
*   **Aksi:**
    1.  Tunjukkan permohonan baru yang baru saja masuk (Status: *Menunggu*).
    2.  Klik tombol **Detail/Edit**.
    3.  Ubah status menjadi **Diterima** atau **Selesai**.
    4.  Simpan.
    5.  (Optional) Tunjukkan notifikasi masuk ke WA warga.
*   **Narasi (Voiceover):**
    "Terakhir, mari kita lihat dari sisi Admin. Semua permohonan yang masuk—baik dari WA maupun Web—akan tampil *real-time* di menu Antrian Permohonan.
    
    Admin dapat memeriksa kelengkapan berkas, seperti foto KTP yang diupload tadi. Jika valid, Admin cukup mengubah status menjadi 'Diterima' atau 'Selesai'.
    
    Yang menarik, saat Admin menyimpan perubahan status, sistem otomatis mengirim notifikasi WhatsApp kembali ke warga. Transparansi terjaga, layanan pun menjadi lebih responsif."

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
