Feature: Log Masuk Admin
  As an Administrator
  I want to login to the system
  So that I can access the dashboard and manage the system

  Scenario: Successful Login with Valid Credentials
    Given admin navigates to the login page
    When admin enters valid "username" and "password"
    And admin clicks the "Masuk" button
    Then admin should be redirected to the dashboard page
    And admin should see the header "Selamat Datang Kembali"

  Scenario: Failed Login with Invalid Credentials
    Given admin navigates to the login page
    When admin enters invalid credentials
    And admin clicks the "Masuk" button
    Then admin should stay on the login page
    And admin should see an error notification