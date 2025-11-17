# Spesifikasi Use Case (Use Case Specification)

Dokumen ini menjelaskan detail alur dari setiap Use Case yang telah didefinisikan dalam Use Case Diagram.

## 1. UC1 - Login Admin

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Login Admin |
| **Aktor** | Admin PPID |
| **Deskripsi** | Admin masuk ke dalam sistem untuk mengakses fitur manajemen. |
| **Pre-condition** | Admin berada di halaman login `/login`. |
| **Post-condition** | Admin berhasil masuk dan diarahkan ke Dashboard `/beranda`. |

**Alur Utama (Main Flow):**
1. Admin membuka halaman login.
2. Sistem menampilkan form login.
3. Admin memasukkan username dan password.
4. Admin menekan tombol "Masuk".
5. Sistem memvalidasi kredensial.
6. Sistem memberikan token akses dan mengarahkan Admin ke Dashboard.

**Alur Alternatif (Alternative Flow):**
*   **A1: Kredensial Salah**
    *   Pada langkah 5, jika validasi gagal:
    *   Sistem tetap di halaman login.
    *   Sistem menampilkan pesan error "Login gagal".

---

## 2. UC2 - Lihat Beranda (Dashboard)

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Lihat Beranda (Dashboard) |
| **Aktor** | Admin PPID |
| **Deskripsi** | Admin melihat ringkasan aktivitas sistem dan statistik. |
| **Pre-condition** | Admin sudah login. |
| **Post-condition** | Data ringkasan ditampilkan. |

**Alur Utama (Main Flow):**
1. Admin mengakses menu "Beranda".
2. Sistem mengambil data statistik (jumlah permohonan, status scraper, sesi chatbot).
3. Sistem menampilkan kartu ringkasan dan grafik aktivitas.
4. Sistem menampilkan tabel permohonan terbaru.

---

## 3. UC3 - Kelola Antrian Permohonan

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Kelola Antrian Permohonan |
| **Aktor** | Admin PPID |
| **Deskripsi** | Admin melihat dan menindaklanjuti permohonan yang masuk. |
| **Pre-condition** | Admin sudah login. |
| **Post-condition** | Status permohonan diperbarui atau detail dilihat. |

**Alur Utama (Main Flow):**
1. Admin mengakses menu "Antrian Permohonan".
2. Sistem menampilkan daftar permohonan dengan status "Pending".
3. Admin memilih salah satu permohonan.
4. Sistem menampilkan halaman "Detail Permohonan" (Read-only).
5. Admin memverifikasi data pemohon (KTP, Rincian).

---

## 4. UC4 - Kelola Daftar Informasi

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Kelola Daftar Informasi |
| **Aktor** | Admin PPID |
| **Deskripsi** | Admin mengelola basis pengetahuan (knowledge base) untuk chatbot. |
| **Pre-condition** | Admin sudah login. |
| **Post-condition** | Informasi baru ditambahkan, diubah, atau dihapus. |

**Alur Utama (Main Flow):**
1. Admin mengakses menu "Daftar Informasi".
2. Sistem menampilkan tabel informasi publik yang tersimpan.

**Sub-flow: Tambah Informasi (UC4a)**
1. Admin menekan tombol "Tambah Informasi".
2. Sistem menampilkan form tambah informasi.
3. Admin mengisi Judul, Konten, Kategori, dll.
4. Admin menekan "Simpan".
5. Sistem menyimpan data dan memperbarui index RAG.

**Sub-flow: Edit Informasi (UC4b)**
1. Admin menekan tombol "Edit" pada salah satu baris.
2. Sistem menampilkan detail informasi di form edit.
3. Admin mengubah konten.
4. Admin menekan "Simpan Perubahan".
5. Sistem memperbarui data.

---

## 5. UC5 - Kelola Scraping

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Kelola Scraping |
| **Aktor** | Admin PPID |
| **Deskripsi** | Admin mengatur jadwal dan target scraping otomatis dari website. |
| **Pre-condition** | Admin sudah login. |
| **Post-condition** | Pengaturan scraping diperbarui atau proses scraping berjalan. |

**Alur Utama (Main Flow):**
1. Admin mengakses menu "Kelola Scraping".
2. Sistem menampilkan status scraper dan jadwal berikutnya.

**Sub-flow: Ubah Jadwal (UC5a)**
1. Admin memilih interval baru di dropdown "Keseringan Perbaruan".
2. Admin menekan "Simpan Pilihan".
3. Sistem memperbarui job scheduler.

**Sub-flow: Manual Trigger (UC5b)**
1. Admin memilih target URL atau "Semua".
2. Admin menekan "Jalankan Scraping".
3. Sistem memulai proses background scraping dan menampilkan notifikasi.

---

## 6. UC6 - Registrasi Permohonan Informasi

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Registrasi Permohonan Informasi (Web) |
| **Aktor** | Pemohon Informasi (Public User) |
| **Deskripsi** | Pengguna publik mengajukan permohonan informasi melalui formulir web. |
| **Pre-condition** | Pengguna mengakses halaman form permohonan publik. |
| **Post-condition** | Data permohonan tersimpan dan tiket dibuat. |

**Alur Utama (Main Flow):**
1. Pengguna membuka halaman "Form Permohonan Informasi".
2. Sistem menampilkan form kosong.
3. Pengguna mengisi data diri (Nama, NIK, Kontak).
4. Pengguna mengunggah dokumen syarat (KTP).
5. Pengguna mengisi rincian informasi yang diminta.
6. Pengguna menekan "Kirim Permohonan".
7. Sistem memvalidasi kelengkapan data.
8. Sistem menyimpan permohonan dan memberikan notifikasi sukses.

---

## 7. UC7 - Tanya Informasi/Dokumen Publik (Via WhatsApp)

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Tanya Informasi/Dokumen Publik |
| **Aktor** | Pemohon Informasi (Public User) |
| **Deskripsi** | Pengguna menanyakan informasi atau meminta dokumen melalui chat WhatsApp dan Chatbot mencarikan jawabannya. |
| **Pre-condition** | Pengguna sudah membuka chat room dengan nomor WhatsApp PPID. |
| **Post-condition** | Pengguna mendapatkan jawaban atau dokumen yang relevan. |

**Alur Utama (Main Flow):**
1. Pengguna mengirim pesan teks berisi pertanyaan (misal: "Apa syarat buat KTP?").
2. Sistem (Chatbot) menerima pesan dan menganalisis intents.
3. Sistem melakukan *Contextual Query Rewriting* untuk memperjelas pertanyaan berdasarkan riwayat chat.
4. Sistem mencari informasi yang relevan di basis pengetahuan (RAG) menggunakan *hybrid search* (teks & vektor).
5. Sistem menyusun jawaban natural language berdasarkan konteks yang ditemukan.
6. Sistem mengirimkan balasan jawaban ke WhatsApp pengguna, lengkap dengan tautan sumber (jika ada).

**Alur Alternatif (Alternative Flow):**
*   **A1: Informasi Tidak Ditemukan**
    *   Sistem tidak menemukan jawaban relevan di Knowledge Base.
    *   Sistem membalas "Maaf, saya tidak menemukan informasi tersebut. Silakan ajukan permohonan resmi."

---

## 8. UC8 - Ajukan Permohonan via WhatsApp

| Atribut | Deskripsi |
| :--- | :--- |
| **Nama Use Case** | Ajukan Permohonan Informasi (Chatbot Flow) |
| **Aktor** | Pemohon Informasi (Public User) |
| **Deskripsi** | Pengguna mengajukan permohonan resmi melalui panduan interaktif Chatbot WhatsApp. |
| **Pre-condition** | Pengguna sudah berinteraksi dengan chatbot. |
| **Post-condition** | Tiket permohonan berhasil dibuat di sistem. |

**Alur Utama (Main Flow):**
1. Pengguna mengirim pesan pemicu (misal: "Saya mau ajukan permohonan").
2. Sistem mendeteksi intent `registrasi_umum` dan menampilkan pesan *Preview/Intro*.
3. Pengguna mengetik "Lanjut" untuk memulai.
4. Sistem meminta data diri secara bertahap (Nama, NIK, Alamat, Pekerjaan, Email, No HP).
5. Sistem meminta rincian informasi yang dibutuhkan.
6. Sistem meminta tujuan penggunaan informasi.
7. Sistem menanyakan Cara Memperoleh Informasi (Melihat/Membaca/Mendengarkan atau Mendapatkan Salinan).
8. Sistem menanyakan Cara Mendapatkan Salinan (Mengambil Langsung, Kurir, Pos, Faksimili, atau Email).
9. Sistem meminta unggah foto KTP.
10. Pengguna mengunggah foto KTP.
11. Sistem meminta dokumen pendukung/TOR (Opsional).
12. Sistem menampilkan ringkasan data untuk konfirmasi.
13. Pengguna mengonfirmasi (Ketik "Ya" atau "Benar").
14. Sistem menyimpan permohonan ke database.
15. Sistem memberikan Nomor Tiket Antrian kepada pengguna.

**Alur Alternatif (Alternative Flow):**
*   **A1: Batal di Tengah Jalan**
    *   Pengguna mengetik "Batal".
    *   Sistem menghentikan sesi registrasi dan menghapus data sementara.
