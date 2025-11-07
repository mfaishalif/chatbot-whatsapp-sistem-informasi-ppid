Feature: Pengelolaan Scraping
  Sebagai seorang Admin,
  Saya harus bisa mengatur proses scraping
  Agar data di Knowledge Base selalu ter-update dari situs web PPID.

  Background:
    Given Admin telah login ke dashboard
    And Admin menavigasi ke halaman "Kelola Scraping"

  Scenario: Admin mengubah frekuensi scraping otomatis
    Given Admin mencatat teks jadwal pembaruan saat ini
    When Admin mengubah dropdown "Frekuensi Pembaruan" menjadi "Setiap Minggu"
    And Admin menekan tombol "Simpan Pilihan"
    Then Teks "Proses scraping otomatis berikutnya" menampilkan jadwal yang baru

  Scenario: Admin menjalankan scraping manual untuk kategori yang terlihat
    # Kita tes kategori yang Anda lihat di layar
    When Admin mencentang kotak "Form Permohonan Informasi"
    And Admin mencentang kotak "Profil"
    And Admin menekan tombol "Jalankan Sekarang"
    Then Admin melihat alert "Proses scraping berhasil dimulai di background!"