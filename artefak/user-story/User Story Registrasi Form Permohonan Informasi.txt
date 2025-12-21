Feature: Registrasi Form Permohonan Informasi
  As a Public User
  I want to submit an information request via web form
  So that I can officially request public documents manually

  Scenario: Successful Manual Request Submission
    Given user navigates to the "Form Permohonan Informasi" page
    When user fills in "Nama" with "Budi Santoso"
    And user fills in "NIK" with "3522000000000001"
    And user fills in "Alamat" with "Jl. Merdeka No. 1"
    And user fills in "Pekerjaan" with "Wiraswasta"
    And user fills in "No. Telepon" with "081234567890"
    And user fills in "Email" with "budi@example.com"
    And user uploads "Upload KTP / Identitas" with file "ktp.jpg"
    And user fills in "Rincian Informasi" with "Laporan Keuangan 2023"
    And user fills in "Tujuan Penggunaan Informasi" with "Penelitian"
    And user selects "Melihat/membaca" for "Cara Memperoleh Informasi"
    And user selects "Email" for "Cara Mendapatkan Salinan Informasi"
    And user clicks "Kirim Permohonan"
    Then user should see a success toast message "Formulir berhasil dikirim!"
    And user should see the ticket number "005/PPID/VI/2025" in a success card

  Scenario: Submission with Incomplete Data
    Given user navigates to the "Form Permohonan Informasi" page
    When user leaves "NIK" empty
    And user clicks "Kirim Permohonan"
    Then user should stay on the form page
    And user should see "NIK minimal 16 digit" validation error
