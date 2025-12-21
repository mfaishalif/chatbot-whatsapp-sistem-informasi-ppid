Feature: Kelola Scraping
  As an Administrator
  I want to manage scraping settings
  So that I can control how the knowledge base updates automatically from the website

  Background:
    Given admin is logged in

  Scenario: View Scraping Automation Settings
    When admin navigates to "Kelola Scraping" page
    Then admin should see section "Otomatisasi Perbaruan Basis Pengetahuan"
    And admin should see "Perbaruan Terjadwal Selanjutnya"
    And admin should see the "Keseringan Perbaruan Otomatis" selector

  Scenario: Change Scraping Schedule
    Given admin is on the "Kelola Scraping" page
    When admin changes "Keseringan Perbaruan Otomatis" to "Setiap Hari"
    And admin clicks "Simpan Pilihan"
    Then admin should see a success toast message containing "Jadwal berhasil diatur"

  Scenario: Run Manual Scraping
    Given admin is on the "Kelola Scraping" page
    Then admin should see section "Kelola Target Scraping"
    When admin selects a scraping target
    And admin clicks "Jalankan Terpilih"
    Then admin should see a success toast message containing "Scraping dimulai"
