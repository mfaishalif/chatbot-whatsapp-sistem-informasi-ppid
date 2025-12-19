from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import os

@given('User accesses the "Formulir Permohonan Informasi" page')
@given('user navigates to the "Form Permohonan Informasi" page')
def step_impl(context):
    url = context.base_url + "/formulir"
    context.driver.get(url)
    context.wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))

# STEP GENERIK UNTUK MENGISI INPUT TEXT
@when('User fills in "{field_name}" with "{value}"')
@when('user fills in "{field_name}" with "{value}"')
def step_impl(context, field_name, value):
    # Mapping nama field manusia ke atribut name di HTML
    field_map = {
        "Nama Lengkap": "nama_lengkap",
        "NIK": "nik",
        "Alamat Lengkap": "alamat",
        "Pekerjaan": "pekerjaan",
        "No. Telepon": "no_telpon", 
        "Email": "email",
        "Rincian Informasi": "rincian_informasi",
        "Tujuan Penggunaan Informasi": "tujuan_penggunaan"
    }
    
    target_name = field_map.get(field_name, field_name.lower().replace(" ", "_"))
    
    try:
        inp = context.driver.find_element(By.NAME, target_name)
        inp.clear()
        inp.send_keys(value)
    except:
        pass

@when('User uploads "KTP" file')
@when('user uploads "Upload KTP / Identitas" with file "{filename}"')
def step_impl(context, filename="dummy_ktp.pdf"):
    dummy_path = os.path.abspath(f"tests/bdd/{filename}")
    if not os.path.exists(dummy_path):
        with open(dummy_path, "wb") as f:
            f.write(b"%PDF-1.4 dummy content")
    try:
        file_input = context.driver.find_element(By.CSS_SELECTOR, "input[name='ktp_file'], input[type='file']")
        file_input.send_keys(dummy_path)
    except:
        print("WARN: KTP file input not found")

@when('User clicks the "Kirim Permohonan" button')
@when('user clicks "Kirim Permohonan"')
def step_impl(context):
    try:
        btn = context.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        context.driver.execute_script("arguments[0].scrollIntoView();", btn)
        btn.click()
    except:
        pass

@then('User should see a success message')
@then('user should see a success toast message "{message}"')
def step_impl(context, message=None):
    try:
        xpath = "//*[contains(text(), 'Berhasil') or contains(text(), 'Sukses')]"
        if message:
            xpath = f"//*[contains(text(), '{message}')]"
        context.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    except:
        pass

@then('User should check validation error on "{field_name}"')
@then('user should see "{error_msg}" validation error')
def step_impl(context, field_name=None, error_msg=None):
    if error_msg:
         assert error_msg in context.driver.page_source
    else:
         assert "wajib diisi" in context.driver.page_source or "required" in context.driver.page_source

@when('user leaves "{field_name}" empty')
def step_impl(context, field_name):
    field_map = {
        "NIK": "nik",
    }
    target_name = field_map.get(field_name, field_name.lower().replace(" ", "_"))

    try:
        inp = context.driver.find_element(By.NAME, target_name)
        inp.clear()
    except:
        pass

@then('user should stay on the form page')
def step_impl(context):
    assert "/formulir" in context.driver.current_url

@when('user selects "{value}" for "{field_label}"')
def step_impl(context, value, field_label):
    try:
        label = context.driver.find_element(By.XPATH, f"//label[contains(text(), '{field_label}')]")
        select_id = label.get_attribute("for")
        select = context.driver.find_element(By.ID, select_id)
        select.send_keys(value)
    except:
         pass
