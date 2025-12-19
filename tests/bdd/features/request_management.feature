Feature: Kelola Antrian Permohonan
  As an Administrator
  I want to view incoming information requests and their details
  So that I can monitor the status of public inquiries

  Background:
    Given admin is logged in

  Scenario: View Pending Request Queue
    When admin navigates to "Antrian Permohonan" page
    Then admin should see a table with columns "No", "Nomor Tiket", "Nama Pemohon", and "Lama Menunggu"
    And the table should show action buttons "Edit"

  Scenario: View Request Detail
    Given admin is viewing the "Antrian Permohonan" list
    When admin clicks the "Edit" button for a request
    Then admin should be redirected to the "Detail Permohonan" page
    And admin should see the header "Form Permohonan Informasi"
    And admin should see read-only field "Nama" populated with the applicant's name
    And admin should see read-only field "NIK" populated with the applicant's NIK
    And admin should see read-only field "Rincian Informasi"

  Scenario: View Request History
    When admin navigates to "Riwayat Permohonan" page
    Then admin should see a table with columns "No", "Nomor Tiket", "Nama Pemohon", "Status", and "Lama Menunggu"
    When admin clicks the "Lihat" button for a history item
    Then admin should be redirected to the "Detail Permohonan" page
