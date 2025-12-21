Feature: Registrasi Permohonan via Form Manual
  Sebagai seorang Pemohon Informasi,
  Saya ingin bisa mengisi formulir permohonan secara mandiri.

  Background:
    Given Pemohon berada di "Halaman Form Permohonan Informasi"

  Scenario: Pemohon berhasil mengirimkan formulir dengan data lengkap
    When Pemohon mengisi field formulir berikut:
      | Field | Value |
      | Nama Lengkap | Citra Lestari |
      | NIK | 3522100202920002 |
      | Alamat | Jl. Diponegoro 5 |
      | Pekerjaan | Jurnalis |
      | No. Telepon | 081234567890 |
      | Email | citra@email.com |
      | Rincian Informasi | Data APBD 2024 |
      | Tujuan Penggunaan | Untuk riset berita |
    And Pemohon mengunggah file "dummy_ktp.pdf" untuk "Upload KTP"
    And Pemohon memilih radio "Memperoleh salinan informasi"
    And Pemohon memilih radio "Email"
    Then Tombol "Kirim Permohonan" dalam keadaan aktif (enabled)
    When Pemohon menekan tombol "Kirim Permohonan"
    # Kita verifikasi dengan alert, BUKAN halaman baru
    Then Pemohon melihat alert "Permohonan berhasil dikirim!"