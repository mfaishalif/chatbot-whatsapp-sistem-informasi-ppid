# Context: Behave (BDD) & Selenium Automation

Gunakan panduan ini sebagai context untuk men-generate User Story dan Test Script.

## 1. Konsep Dasar BDD (Behavior Driven Development)
- **Tujuan**: Menjembatani komunikasi antara bisnis dan teknis menggunakan bahasa natural.
- **Komponen Utama**: 
  - `Feature File` (.feature): Berisi skenario dalam bahasa Gherkin.
  - `Step Definitions` (.py): Implementasi kode Python untuk setiap langkah Gherkin.

## 2. Struktur Gherkin (.feature)
Setiap file feature harus memiliki struktur berikut:

- **Feature**: Deskripsi fungsionalitas level tinggi.
- **Scenario**: Contoh perilaku spesifik yang akan dites.
- **Steps**:
  - `Given`: **Prekondisi**. Menyiapkan sistem ke status awal yang diketahui (misal: "Given user is on login page").
  - `When`: **Aksi User**. Interaksi yang mengubah status sistem (misal: "When user enters valid credentials").
  - `Then`: **Hasil/Outcome**. Verifikasi hasil yang diharapkan (misal: "Then dashboard page is displayed").
  - `And` / `But`: Menyambung step sebelumnya.

- **Scenario Outline**: Untuk menjalankan skenario yang sama dengan data berbeda menggunakan tabel `Examples`.

## 3. Implementasi Python & Selenium (`steps/`)
Gunakan library `behave` dan `selenium`.

### Pola Mapping Step
```python
from behave import given, when, then
from selenium.webdriver.common.by import By

@given('user berada di halaman login')
def step_impl(context):
    context.browser.get("http://localhost:3000/login")

@when('user mengisi username "{username}"')
def step_impl(context, username):
    context.browser.find_element(By.ID, "username").send_keys(username)
```

### Context Object
- Gunakan variabel `context` untuk berbagi data antar step.
- Contoh: `context.browser` (untuk driver selenium), `context.response` (untuk data hasil).

## 4. Lifecycle & Fixtures (`environment.py`)
Gunakan `features/environment.py` untuk mengelola lifecycle browser agar efisien dan bersih.

**Contoh Setup Selenium di environment.py:**
```python
from behave import fixture, use_fixture
from selenium import webdriver

@fixture
def browser_chrome(context):
    # Setup
    context.browser = webdriver.Chrome()
    context.browser.implicitly_wait(10)
    yield context.browser
    # Teardown
    context.browser.quit()

def before_all(context):
    # Browser nyala sekali untuk semua test (lebih cepat)
    use_fixture(browser_chrome, context)

# Atau before_scenario jika ingin bersih tiap test
# def before_scenario(context, scenario):
#     use_fixture(browser_chrome, context)
```

## 5. Tagging
Gunakan tags untuk mengatur eksekusi test:
- `@wip`: Work in progress.
- `@slow`: Test yang lambat.
- `@ui`: Test yang membutuhkan browser.

## 6. Instruksi Prompting
Saat meminta AI membuat test:
1. Minta **User Story** dengan format: "As a [role], I want [feature], So that [benefit]".
2. Minta **Acceptance Criteria** dalam format Gherkin (Given-When-Then).
3. Minta implementasi **Step Definitions** menggunakan Selenium WebDriver.
