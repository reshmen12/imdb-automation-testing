c.from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time

# Replace with your actual path to chromedriver.exe
driver_path = r"C:\webdriver\chromedriver\chromedriver-win64\chromedriver.exe"  # ✅ CORRECT

service = Service(driver_path)
driver = webdriver.Chrome(service=service)

driver.get("htt     ps://www.netacad.com/ṇ.,[[]]")
driver.maximize_window()

time.sleep(50)
driver.find_element(By.XPATH, "#content > div > div > div > div.app-layout__header--ywueY > div > div > div.header-actions > div:nth-child(2) > a > div > svg").click()
print("Page Title:", driver.title)
if "Crunchyroll" in driver.title:
    print("✅ Test Passed: Title is correct")
else:
    print("❌ Test Failed: Title is incorrect")

try:
    login_button = driver.find_element(By.LINK_TEXT, "Log In")
    login_button.click()
    print("✅ Login button clicked")
except Exception as e:
    print("❌ Login button error:", e)

time.sleep(5)
driver.quit()
