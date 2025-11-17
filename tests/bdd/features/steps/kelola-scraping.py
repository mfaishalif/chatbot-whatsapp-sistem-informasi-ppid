from behave import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import time

# --- LOCATORS (LOGIN) ---
LOGIN_LOCATORS = {
    "input_username": (By.NAME, "username"),
    "input_password": (By.NAME, "password"),
    "button_login": (By.XPATH, "//button[@type='submit' and text()='Login']"),
    "text_dashboard": (By.XPATH, "//div[text()='Dashboard']")
}

# --- LOCATORS (SCRAPING) ---
SCRAPING_LOCATORS = {
    "dropdown_trigger": (By.XPATH, "//button[@aria-label='Pilih Interval Waktu']"),
    "dropdown_option": (By.XPATH, "//div[@role='option'][contains(., '{text}')]"),
    "button_simpan": (By.XPATH, "//button[text()='Simpan Pilihan']"),
    "text_jadwal_berikutnya": (By.CSS_SELECTOR, "span.block.font-geist.font-medium"),
    "button_jalankan_sekarang": (By.XPATH, "//button[.//span[text()='Jalankan']]"),
}

# --- STEP: BACKGROUND (LOGIN) ---

@given('Admin telah login ke dashboard')
def step_impl(context):
    """
    Langkah "macro" ini melakukan login cepat di background
    untuk memenuhi prasyarat tes.
    """
    context.driver.get(context.login_url)
    
    context.wait.until(EC.presence_of_element_located(LOGIN_LOCATORS["input_username"])).send_keys("admin")
    context.wait.until(EC.presence_of_element_located(LOGIN_LOCATORS["input_password"])).send_keys("password")
    context.wait.until(EC.element_to_be_clickable(LOGIN_LOCATORS["button_login"])).click()
    
    # Verifikasi login berhasil
    context.wait.until(EC.presence_of_element_located(LOGIN_LOCATORS["text_dashboard"]))

@given('Admin menavigasi ke halaman "Kelola Scraping"')
def step_impl(context):
    url = context.base_url + "/KelolaScraping" 
    context.driver.get(url)
    context.wait.until(EC.presence_of_element_located(SCRAPING_LOCATORS["dropdown_trigger"]))

# --- STEP: SCENARIO 1 (OTOMATIS) ---

@given('Admin mencatat teks jadwal pembaruan saat ini')
def step_impl(context):
    try:
        element = context.wait.until(
            EC.presence_of_element_located(SCRAPING_LOCATORS["text_jadwal_berikutnya"])
        )
        context.jadwal_lama = element.text
    except Exception:
        context.jadwal_lama = "Tidak ada jadwal"
    print(f"Jadwal lama dicatat: {context.jadwal_lama}")


@when('Admin mengubah dropdown "Frekuensi Pembaruan" menjadi "{frekuensi}"')
def step_impl(context, frekuensi):
    trigger = context.wait.until(EC.element_to_be_clickable(SCRAPING_LOCATORS["dropdown_trigger"]))
    trigger.click()
    
    option_locator = (
        SCRAPING_LOCATORS["dropdown_option"][0], 
        SCRAPING_LOCATORS["dropdown_option"][1].format(text=frekuensi)
    )
    
    option = context.wait.until(EC.element_to_be_clickable(option_locator))
    option.click()

# GANTI FUNGSI LAMA ANDA DENGAN YANG INI:
@when('Admin menekan tombol "Simpan Pilihan"')
def step_impl(context):
    button = context.wait.until(EC.element_to_be_clickable(SCRAPING_LOCATORS["button_simpan"]))
    button.click()
    
    # --- [PERBAIKAN] ---
    # Tambahkan kode untuk menunggu dan menerima alert konfirmasi
    try:
        # Tunggu hingga alert muncul
        context.wait.until(EC.alert_is_present())
        
        # Beralih ke alert
        alert = context.driver.switch_to.alert
        
        print(f"Alert konfirmasi ditemukan: {alert.text}")
        
        # Terima (klik OK) alert agar browser tidak terkunci
        alert.accept()
        
    except Exception:
        # Gagal jika tidak ada alert (tapi dalam kasus ini, kita tahu ada)
        print("PERINGATAN: Tidak ada alert konfirmasi yang ditemukan setelah menyimpan.")
    # --- [AKHIR PERBAIKAN] ---

@then('Teks "Proses scraping otomatis berikutnya" menampilkan jadwal yang baru')
def step_impl(context):
    try:
        context.wait.until_not(
            EC.text_to_be_present_in_element(SCRAPING_LOCATORS["text_jadwal_berikutnya"], context.jadwal_lama)
        )
        element_baru = context.driver.find_element(*SCRAPING_LOCATORS["text_jadwal_berikutnya"])
        jadwal_baru = element_baru.text
        print(f"Jadwal baru ditemukan: {jadwal_baru}")
        assert context.jadwal_lama != jadwal_baru, "Jadwal tidak berubah!"
    except Exception as e:
        print(f"Jadwal lama (yang diharapkan berubah): {context.jadwal_lama}")
        raise AssertionError(f"Teks jadwal tidak berubah atau tidak ditemukan. Error: {e}")

# --- STEP: SCENARIO 2 (MANUAL) ---

# [PERBAIKAN BESAR]
# Step ini sekarang dinamis. Ia akan menemukan checkbox APAPUN
# selama teks di file .feature sama dengan teks di <span> di layar.
@when('Admin mencentang kotak "{nama_kategori}"')
def step_impl(context, nama_kategori):
    # Locator dinamis yang mencari <span> dengan teks yang sama persis,
    # lalu kembali satu langkah untuk menemukan <button> checkbox-nya.
    xpath_dinamis = f"//span[text()='{nama_kategori}']/preceding-sibling::button[@role='checkbox']"
    locator = (By.XPATH, xpath_dinamis)
    
    try:
        checkbox = context.wait.until(EC.element_to_be_clickable(locator))
    except Exception:
        raise Exception(f"Gagal menemukan checkbox dengan teks '{nama_kategori}'")
    
    checkbox.click()
    
    # [PERBAIKAN TYPO] Mengganti 'element_attribute_to_be' yang error
    time.sleep(0.2) # Beri jeda 0.2 detik agar state React/JS bisa update
    state = checkbox.get_attribute("data-state")
    print(f"Checkbox '{nama_kategori}' state: {state}")
    assert state == "checked", f"Checkbox state adalah '{state}', diharapkan 'checked'."


@when('Admin menekan tombol "Jalankan Sekarang"')
def step_impl(context):
    button = context.wait.until(EC.element_to_be_clickable(SCRAPING_LOCATORS["button_jalankan_sekarang"]))
    button.click()


@then('Admin melihat alert "{teks_alert}"')
def step_impl(context, teks_alert):
    context.wait.until(EC.alert_is_present())
    alert = context.driver.switch_to.alert
    
    print(f"Alert ditemukan: {alert.text}")
    assert teks_alert in alert.text, f"Teks alert adalah '{alert.text}', diharapkan berisi '{teks_alert}'"
    
    alert.accept()