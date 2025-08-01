from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.maximize_window()
driver.get("https://www.nike.com/in/")

assert "Nike" in driver.title, "Nike website did not load properly"


sign_in_button = driver.find_element(By.XPATH, "//p[normalize-space()='Sign In']")
assert sign_in_button.is_displayed(), "Sign In button is not visible"
sign_in_button.click()
time.sleep(5)


assert "username" in driver.page_source.lower(), "Sign in page did not load"

username_field = driver.find_element(By.XPATH, "//input[@id='username']")
assert username_field.is_displayed(), "Username field is not visible"
username_field.send_keys("dharaniok@gmail.com")


entered_email = username_field.get_attribute("value")
assert entered_email == "dharaniok@gmail.com", "Email was not entered correctly"

driver.back()
time.sleep(5)


assert "Nike" in driver.title, "Did not navigate back to main page"

driver.quit()