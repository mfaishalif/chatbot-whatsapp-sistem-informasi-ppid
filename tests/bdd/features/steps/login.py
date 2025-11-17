from behave import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import time

# --- CATATAN LOCATOR ---
# Berdasarkan HTML Anda, locator yang paling stabil adalah atribut 'name' dan 'type'.
# ID "«r0»-form-item" terlihat dinamis dan tidak boleh digunakan.

LOCATORS = {
    "input_username": (By.NAME, "username"),
    "input_password": (By.NAME, "password"), # Asumsi. Lihat catatan di bawah.
    "button_login": (By.XPATH, "//button[@type='submit' and text()='Login']"),
    "text_dashboard": (By.XPATH, "//div[text()='Dashboard']"),
    "text_error": (By.XPATH, "//div[contains(text(), 'Invalid username or password')]")
}

# *** CATATAN PENTING ***
# HTML yang Anda berikan untuk input password memiliki name="username".
# Ini kemungkinan besar adalah kesalahan copy-paste. 
# Saya berasumsi locator yang benar adalah name="password".
# Jika tes gagal di step password, periksa kembali HTML Anda dan update "input_password" di atas.


# --- IMPLEMENTASI STEPS ---
# CATATAN: Semua 'context.browser' TELAH DIGANTI menjadi 'context.driver'

@given('Admin berada di halaman login')
def step_impl(context):
    context.driver.get(context.login_url)

@when('Admin memasukkan username "{username}"')
def step_impl(context, username):
    # Tunggu elemennya muncul, lalu ketikkan username
    element = context.wait.until(
        EC.presence_of_element_located(LOCATORS["input_username"])
    )
    element.send_keys(username)

@when('Admin memasukkan password "{password}"')
def step_impl(context, password):
    # Tunggu elemennya muncul, lalu ketikkan password
    element = context.wait.until(
        EC.presence_of_element_located(LOCATORS["input_password"])
    )
    element.send_keys(password)

@when('Admin menekan tombol "Login"')
def step_impl(context):
    # Tunggu elemennya bisa di-klik, lalu klik
    element = context.wait.until(
        EC.element_to_be_clickable(LOCATORS["button_login"])
    )
    element.click()

@then('Admin berhasil masuk')
def step_impl(context):
    # Verifikasi berhasil dengan menunggu teks "Dashboard" muncul
    context.wait.until(
        EC.presence_of_element_located(LOCATORS["text_dashboard"])
    )

@then('Admin diarahkan ke halaman "Dashboard"')
def step_impl(context):
    # Verifikasi bahwa kita sudah tidak lagi di halaman login
    # Kita tunggu URL-nya berubah dari URL login
    context.wait.until(EC.url_changes(context.login_url))
    
    # Verifikasi bahwa URL saat ini BUKAN lagi URL login
    current_url = context.driver.current_url
    assert context.login_url not in current_url

@then('Admin gagal masuk')
def step_impl(context):
    # Verifikasi gagal dengan menunggu pesan error muncul
    context.wait.until(
        EC.presence_of_element_located(LOCATORS["text_error"])
    )

@then('Admin tetap berada di halaman login')
def step_impl(context):
    # Verifikasi bahwa URL *masih* URL login
    # Beri sedikit waktu agar URL tidak "sedang berubah"
    time.sleep(0.5) 
    assert context.login_url in context.driver.current_url

@then('Admin melihat pesan error "{pesan_error}"')
def step_impl(context, pesan_error):
    # Kita cari elemen yang berisi teks error
    xpath_error = f"//div[contains(text(), '{pesan_error}')]"
    element = context.wait.until(
        EC.presence_of_element_located((By.XPATH, xpath_error))
    )
    assert element.is_displayed()