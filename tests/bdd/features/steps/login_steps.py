from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

@given('admin navigates to the login page')
def step_impl(context):
    context.driver.get(context.login_url)

@when('admin enters valid "{username}" and "{password}"')
def step_impl(context, username, password):
    # Tunggu sebentar agar elemen muncul
    user_field = context.wait.until(EC.visibility_of_element_located((By.ID, "username")))
    pass_field = context.driver.find_element(By.ID, "password")
    
    # Isi data (gunakan data dummy jika string literal "username" diteruskan)
    u_val = "admin" if username == "username" else username
    p_val = "admin123" if password == "password" else password
    
    user_field.clear()
    user_field.send_keys(u_val)
    pass_field.clear()
    pass_field.send_keys(p_val)

@when('admin enters invalid credentials')
def step_impl(context):
    user_field = context.wait.until(EC.visibility_of_element_located((By.ID, "username")))
    pass_field = context.driver.find_element(By.ID, "password")
    
    user_field.clear()
    user_field.send_keys("wronguser")
    pass_field.clear()
    pass_field.send_keys("wrongpass")

@when('admin clicks the "Masuk" button')
def step_impl(context):
    # Menggunakan selector tombol type=submit
    submit_btn = context.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    submit_btn.click()

@then('admin should be redirected to the dashboard page')
def step_impl(context):
    try:
        # Verifikasi URL berubah (tidak lagi di login)
        context.wait.until(lambda d: "/Login" not in d.current_url)
        # Atau cek elemen dashboard spesifik
        context.wait.until(EC.url_contains("/admin/dashboard"))
    except TimeoutException:
        assert False, f"Failed to redirect to dashboard. Current URL: {context.driver.current_url}"

@then('admin should see the header "{text}"')
def step_impl(context, text):
    try:
        # Header dashboard biasanya h1 atau elemen dengan teks tertentu
        element = context.wait.until(EC.text_to_be_present_in_element((By.TAG_NAME, "h1"), text))
    except TimeoutException:
         # Fallback cek page source jika exact match gagal
        assert text in context.driver.page_source, f"Header '{text}' not found in page."

@then('admin should stay on the login page')
def step_impl(context):
    assert "/Login" in context.driver.current_url, "User redirected away from login unexpectedly."

@then('admin should see an error notification')
def step_impl(context):
    # Asumsi ada elemen notifikasi error, misal toast atau alert
    try:
        # Coba cari elemen yg mengandung kata "gagal" atau class error
        # Sesuaikan selector ini dengan aplikasi Anda (misal: .Toastify__toast--error atau .error-message)
        context.wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Gagal') or contains(text(), 'Error')]")))
    except TimeoutException:
        assert False, "Error notification not displayed."
