# File: features/environment.py
# Menggunakan webdriver-manager untuk setup otomatis

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
import time

def before_all(context):
    """
    Berjalan sekali sebelum semua tes dimulai.
    Menggunakan ChromeDriverManager untuk menginstal/mendapatkan driver.
    """
    print("Mencoba membuat browser (context.driver)...")
    
    # 1. Setup Service menggunakan webdriver-manager (sesuai permintaan)
    service = ChromeService(ChromeDriverManager().install())
    
    # 2. Inisialisasi WebDriver
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    
    # MENGGUNAKAN context.driver SESUAI PERMINTAAN ANDA
    context.driver = webdriver.Chrome(service=service, options=options)
    
    # 3. Setup Explicit Wait (Sangat direkomendasikan)
    # Step definitions akan menggunakan context.wait.until(...)
    context.wait = WebDriverWait(context.driver, 10) # Tunggu maks 10 detik

    # 4. Setup variabel global untuk tes
    context.base_url = "http://localhost:5173"
    context.login_url = context.base_url + "/Login"
    
    # 5. Setup Jendela Browser
    context.driver.maximize_window()
    print("Browser (context.driver) berhasil dibuat.")

def after_scenario(context, scenario):
    """
    Berjalan setelah SETIAP skenario selesai.
    Ini akan me-reset browser (membuatnya "logout") dengan menghapus cookies.
    """
    if hasattr(context, 'driver'):
        # 1. Hapus semua cookie sesi untuk 'logout' paksa
        context.driver.delete_all_cookies()
        
        # 2. Reset halaman ke 'about:blank' agar skenario berikutnya mulai bersih
        context.driver.get("about:blank")
        # print(f"Skenario '{scenario.name}' selesai. Browser di-reset.")

def after_all(context):
    """
    Berjalan sekali setelah semua tes selesai.
    Ini akan menutup browser secara otomatis.
    """
    if hasattr(context, 'driver'):
        print("Semua tes selesai. Menutup browser.")
        context.driver.quit()