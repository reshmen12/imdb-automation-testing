from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()

driver.maximize_window()
driver.get("https://www.imdb.com")
time.sleep(3)

search_input_by_id = driver.find_element(By.ID, "suggestion-search")
search_input_by_id.send_keys("Oppenheimer")
time.sleep(2)

search_input_by_name = driver.find_element(By.NAME, "q")
search_input_by_name.clear()
search_input_by_name.send_keys("Inception")
time.sleep(2)

sign_in_button = driver.find_element(By.CLASS_NAME, "imdb-header__signin-text")
print("Class Name Text:", sign_in_button.text)
time.sleep(2)


first_input_tag = driver.find_element(By.TAG_NAME, "input")
print("Tag Name Placeholder:", first_input_tag.get_attribute("placeholder"))
time.sleep(2)


top_250_movies = driver.find_element(By.LINK_TEXT, "Top 250 Movies")
print("Link Text Found:", top_250_movies.text)
time.sleep(2)

top_250_partial = driver.find_element(By.PARTIAL_LINK_TEXT, "Top 250")
print("Partial Link Text Found:", top_250_partial.text)
time.sleep(2)

search_button = driver.find_element(By.CSS_SELECTOR, "button.ipc-icon-button.search__button")
search_button.click()
print("Clicked search button using CSS Selector")
time.sleep(3)

imdb_logo = driver.find_element(By.XPATH, "//a[@id='home_img_holder']")
print("IMDb Logo href:", imdb_logo.get_attribute("href"))
time.sleep(2)

driver.quit()