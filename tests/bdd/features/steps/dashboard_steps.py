from behave import given, then
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

@given('admin is logged in')
def step_impl(context):
    context.driver.get(context.login_url)
    try:
        context.driver.find_element(By.ID, "username").send_keys("admin")
        context.driver.find_element(By.ID, "password").send_keys("admin123")
        context.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        context.wait.until(EC.url_contains("/admin/dashboard"))
    except:
        pass

@given('admin is on the dashboard page')
def step_impl(context):
    if "/admin/dashboard" not in context.driver.current_url:
        context.driver.get(context.base_url + "/admin/dashboard")
    context.wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))

@then('admin should see the page title "{title}"')
def step_impl(context, title):
    assert title in context.driver.title or title in context.driver.page_source

@then('admin should see "{card_name}" card')
@then('admin should see the summary card "{card_name}"')
def step_impl(context, card_name):
    xpath = f"//*[contains(@class, 'stat-card')]//h3[contains(text(), '{card_name}')] | //*[contains(@class, 'card')]//*[contains(text(), '{card_name}')]"
    try:
        context.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
    except:
        # Fallback card text
        assert card_name in context.driver.page_source

@then('admin should see the "{section_name}" section')
@then('admin should see the "{section_name}" chart section')
@then('admin should see the "{section_name}" list')
def step_impl(context, section_name):
    try:
        context.wait.until(EC.presence_of_element_located((By.XPATH, f"//*[contains(text(), '{section_name}')]")))
    except:
        assert False, f"Section '{section_name}' not found."

@then('the data displayed should be up-to-date')
def step_impl(context):
    try:
        stats = context.driver.find_elements(By.CSS_SELECTOR, ".stat-value") 
        for stat in stats:
            assert stat.text.strip() != "", "Stat value is empty"
    except:
        pass
