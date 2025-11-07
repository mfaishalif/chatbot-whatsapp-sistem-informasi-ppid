Feature: Autentikasi Admin
  Sebagai seorang Admin,
  Saya harus bisa login ke dashboard
  Agar saya dapat mengelola sistem PPID.

  Background:
    Given Admin berada di halaman login

  Scenario: Admin login dengan kredensial yang valid
    When Admin memasukkan username "admin"
    And Admin memasukkan password "password"
    And Admin menekan tombol "Login"
    Then Admin berhasil masuk
    And Admin diarahkan ke halaman "Dashboard"

  Scenario: Admin login dengan kredensial yang salah
    When Admin memasukkan username "invalid"
    And Admin memasukkan password "invalid"
    And Admin menekan tombol "Login"
    Then Admin gagal masuk
    And Admin tetap berada di halaman login
    And Admin melihat pesan error "Invalid username or password"