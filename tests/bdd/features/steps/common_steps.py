from behave import given, when, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

@then('admin should see section "{section_name}"')
def step_impl(context, section_name):
    # Cek h3/h2/h4 section
    xpath = f"//*[contains(text(), '{section_name}')]"
    context.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))

@then('admin should see a success toast message containing "{message}"')
def step_impl(context, message):
    # Selector toast generik (misal react-toastify)
    try:
        xpath = f"//*[contains(@class, 'toast') or contains(@role, 'alert')]//*[contains(text(), '{message}')]"
        context.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    except:
        assert message in context.driver.page_source, f"Toast '{message}' not found"

@when('admin clicks "{text}"')
def step_impl(context, text):
    # Klik tombol berdasarkan teks
    try:
        xpath = f"//button[contains(text(), '{text}')] | //a[contains(text(), '{text}')]"
        btn = context.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        btn.click()
    except:
        assert False, f"Clickable element with text '{text}' not found"
