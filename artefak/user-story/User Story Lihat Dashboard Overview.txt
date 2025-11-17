Feature: Lihat Dashboard Overview
  As an Administrator
  I want to view the dashboard
  So that I can see a summary of system activities

  Background:
    Given admin is logged in
    And admin is on the dashboard page

  Scenario: View Dashboard Statistics and Activity
    Then admin should see the page title "Dashboard Overview"
    And admin should see the summary card "Permohonan Menunggu"
    And admin should see the summary card "Total Permohonan"
    And admin should see the summary card "Sesi Chatbot Aktif"
    And admin should see the summary card "Informasi Terindeks"
    And admin should see the "Tren Aktivitas" chart section
    And admin should see the "Permohonan Terbaru" list
