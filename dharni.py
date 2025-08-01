from selenium import webdriver
from selenium.webdriver.common.by import By
import time

driver = webdriver.Chrome()
driver.maximize_window()
driver.get("https://www.amazon.in/?&tag=googhydrabk1-21&ref=pd_sl_5szpgfto9i_e&adgrpid=155259813593&hvpone=&hvptwo=&hvadid=674893540034&hvpos=&hvnetw=g&hvrand=17577716571061596617&hvqmt=e&hvdev=c&hvdvcmdl=&hvlocint=&hvlocphy=9298733&hvtargid=kwd-64107830&hydadcr=14452_2316413&gad_source=1")

driver.find_element(By.CSS_SELECTOR, "button[class='btn btn--ghost loginBtn--lfDa2']").click()

time.sleep(5)
driver.quit()

