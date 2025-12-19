Feature: Kelola Informasi (Knowledge Base)
  As an Administrator
  I want to manage public information
  So that the chatbot has up-to-date knowledge to answer user queries

  Background:
    Given admin is logged in

  Scenario: View Information List
    When admin navigates to "Daftar Informasi" page
    Then admin should see a table with columns "No", "Nama Informasi", "Kategori", "Penulis", "Sumber", and "Tanggal"

  Scenario: Add New Information
    Given admin navigates to the "Tambah Informasi" page
    When admin fills in "Nama Informasi" with "Jadwal Pelayanan"
    And admin fills in "Kategori" with "Umum"
    And admin fills in "Konten" with "Senin-Jumat pukul 08.00 - 15.00 WIB"
    And admin clicks "Simpan"
    Then admin should see a success toast message "Informasi berhasil ditambahkan!"

  Scenario: Edit Information
    Given admin is viewing the "Daftar Informasi" list
    When admin clicks "Edit" on an information item
    Then admin should be on the "Detail Informasi Publik" page
    When admin updates "Konten" to "Senin-Kamis 08.00-15.00, Jumat 08.00-11.00"
    And admin clicks "Simpan Perubahan"
    Then admin should see a success toast message "Informasi berhasil diperbarui!"
