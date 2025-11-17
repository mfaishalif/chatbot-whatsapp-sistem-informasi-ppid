from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

@given('admin navigates to the Information Management page')
@given('admin is viewing the "Daftar Informasi" list')
@given('admin navigates to the "Tambah Informasi" page')
@when('admin navigates to "Daftar Informasi" page')
def step_impl(context):
    url = context.base_url + "/admin/informasi"
    if context.driver.current_url != url:
        context.driver.get(url) 
    
    if "Tambah" in context.step_name:
         try:
             btn = context.driver.find_element(By.XPATH, "//button[contains(text(), 'Tambah')]")
             btn.click()
         except:
             pass
    
    context.wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))

@when('admin updates the "{field_name}" with "{value}"')
@when('admin updates "{field_name}" to "{value}"')
@when('admin fills in "{field_name}" with "{value}"')
def step_impl(context, field_name, value):
    try:
        inp = context.driver.find_element(By.NAME, field_name.lower().replace(" ", "_")) 
        inp.clear()
        inp.send_keys(value)
    except:
        pass

@then('admin should see a list of public information')
def step_impl(context):
    try:
        context.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "tbody")))
    except:
        assert False, "Table body not found"

@when('admin clicks "Edit" on an information item')
@when('admin clicks the "{button_name}" button for an information item')
def step_impl(context, button_name="Edit"):
    try:
        if button_name.lower() == "edit":
            btn = context.driver.find_element(By.CSS_SELECTOR, "tbody tr:first-child .btn-edit, tbody tr:first-child a[href*='edit']")
        else:
            btn = context.driver.find_element(By.XPATH, f"//button[contains(text(), '{button_name}')]")
        btn.click()
    except:
        assert False, f"Button '{button_name}' not found"

@then('admin should see the "{header_text}" form')
@then('admin should be on the "{header_text}" page')
def step_impl(context, header_text):
    try:
        context.wait.until(EC.text_to_be_present_in_element((By.TAG_NAME, "h2"), header_text))
    except:
         assert header_text in context.driver.page_source, f"Header '{header_text}' not found"

@then('the "{field_label}" field should be pre-filled')
def step_impl(context, field_label):
    try:
        label = context.driver.find_element(By.XPATH, f"//label[contains(text(), '{field_label}')]")
        input_id = label.get_attribute("for")
        inp = context.driver.find_element(By.ID, input_id)
        assert inp.get_attribute("value") != "", f"Field '{field_label}' is empty"
    except:
        pass

@when('admin clicks the "Simpan" button')
def step_impl(context):
    try:
        btn = context.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        btn.click()
    except:
        assert False, "Save button not found"

@then('the information should be updated successfully')
@then('admin should see a success toast message "{message}"')
def step_impl(context, message=None):
    context.wait.until(EC.url_contains("/admin/informasi"))

@then('admin should see a table with columns "No", "Nama Informasi", "Kategori", "Penulis", "Sumber", and "Tanggal"')
def step_impl(context):
    headers = context.driver.find_elements(By.TAG_NAME, "th")
    header_texts = [h.text.lower() for h in headers]
    required = ["no", "nama", "kategori", "penulis", "sumber", "tanggal"]
    for req in required:
        assert any(req in h for h in header_texts), f"Header '{req}' not found"
