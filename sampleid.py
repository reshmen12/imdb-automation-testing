from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.maximize_window()
driver.get("https://www.imdb.com/")

driver.find_element(By.ID, "suggestion-search").send_keys("The Fantastic Four")

time.sleep(5)
driver.quit()
