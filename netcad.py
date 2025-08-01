from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.maximize_window()
driver.get("https://www.netacad.com/")

driver.find_element(By.XPATH, "//a[@class='btn btn--primary btn--large btn--justified']").click()

# Wait for user input before closing the browser
input("Press Enter to close the browser...")
driver.quit()

