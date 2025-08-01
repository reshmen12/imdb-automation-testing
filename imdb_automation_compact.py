import logging
import time
import random
import string
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

class IMDBAutomation:
    def __init__(self):
        """Initialize automation with logging and driver"""
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Setup Chrome driver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, 15)
            
            self.logger.info("✅ Chrome driver setup successfully")
            return True
        except Exception as e:
            self.logger.error(f"❌ Driver setup failed: {str(e)}")
            return False
    
    def generate_user_data(self):
        """Generate random user data"""
        random_string = ''.join(random.choices(string.ascii_lowercase, k=8))
        return {
            'name': f"Test{random_string.capitalize()}",
            'email': f"test{random_string}@example.com",
            'password': f"Test@{random_string}123"
        }
    
    def show_alert(self, message):
        """Show JavaScript alert"""
        try:
            self.driver.execute_script(f"alert('{message}');")
            time.sleep(2)
            self.driver.switch_to.alert.accept()
        except Exception:
            pass
    
    def go_to_imdb(self):
        """Navigate to IMDB homepage"""
        try:
            self.logger.info("🌐 Navigating to IMDB...")
            self.driver.get("https://www.imdb.com")
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            self.show_alert("Successfully navigated to IMDB!")
            return True
        except Exception as e:
            self.logger.error(f"❌ Failed to navigate: {str(e)}")
            return False
    
    def click_sign_in(self):
        """Click sign in button"""
        try:
            self.logger.info("🔍 Looking for sign in button...")
            time.sleep(3)
            
            selectors = ["//a[contains(@href, 'signin')]", "//a[contains(text(), 'Sign')]", "a[href*='signin']"]
            
            for selector in selectors:
                try:
                    if selector.startswith("//"):
                        element = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    
                    element.click()
                    self.logger.info("✅ Sign in button clicked!")
                    self.show_alert("Sign in button clicked!")
                    time.sleep(3)
                    return True
                except TimeoutException:
                    continue
            
            return False
        except Exception as e:
            self.logger.error(f"❌ Sign in failed: {str(e)}")
            return False
    
    def create_account(self, user_data):
        """Click create account and fill form"""
        try:
            self.logger.info("📝 Starting account creation...")
            
            selectors = ["//*[@id='signin-options']/div/div[2]/a", "//a[contains(text(), 'Create')]", "a[href*='register']"]
            
            for selector in selectors:
                try:
                    if selector.startswith("//") or selector.startswith("//*"):
                        element = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    
                    try:
                        element.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", element)
                    
                    self.logger.info("✅ Create account link clicked!")
                    break
                except TimeoutException:
                    continue
            
            time.sleep(3)
            self.fill_form(user_data)
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Account creation failed: {str(e)}")
            return False
    
    def fill_form(self, user_data):
        """Fill registration form with user data"""
        try:
            self.logger.info("📋 Filling registration form...")
            self.driver.save_screenshot("registration_form.png")
            
            # Find all visible input fields and fill them
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            filled_count = 0
            
            for field in inputs:
                if not field.is_displayed() or not field.is_enabled():
                    continue
                    
                field_type = field.get_attribute("type") or "text"
                field_name = field.get_attribute("name") or ""
                
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", field)
                    field.clear()
                    
                    if field_type == "email" or "email" in field_name.lower():
                        field.send_keys(user_data['email'])
                        self.logger.info(f"✅ Email filled: {user_data['email']}")
                        filled_count += 1
                    elif field_type == "password" or "password" in field_name.lower():
                        field.send_keys(user_data['password'])
                        self.logger.info("✅ Password filled")
                        filled_count += 1
                    elif field_type == "text" and filled_count == 0:
                        field.send_keys(user_data['name'])
                        self.logger.info(f"✅ Name filled: {user_data['name']}")
                        filled_count += 1
                except:
                    continue
            
            self.logger.info(f"✅ Filled {filled_count} form fields")
            self.show_alert(f"Form filled! ({filled_count} fields)")
            self.submit_form()
            
        except Exception as e:
            self.logger.error(f"❌ Form filling failed: {str(e)}")
    
    def submit_form(self):
        """Submit the registration form"""
        try:
            selectors = ['#continue', '[type="submit"]', '//button[contains(text(), "Create")]', 'button[type="submit"]']
            
            for selector in selectors:
                try:
                    if selector.startswith("//"):
                        button = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    
                    button.click()
                    self.logger.info("✅ Form submitted!")
                    self.show_alert("Registration form submitted!")
                    return True
                except TimeoutException:
                    continue
            
            self.logger.warning("⚠️ Submit button not found")
            return False
        except Exception as e:
            self.logger.error(f"❌ Form submission failed: {str(e)}")
            return False
    
    def run_automation(self):
        """Run the complete automation"""
        try:
            self.logger.info("🚀 Starting IMDB automation...")
            
            # Setup
            if not self.setup_driver():
                return False
            
            user_data = self.generate_user_data()
            self.logger.info(f"👤 Generated user: {user_data}")
            
            # Execute steps
            if not self.go_to_imdb():
                return False
            
            if not self.click_sign_in():
                return False
            
            if not self.create_account(user_data):
                return False
            
            self.logger.info("🎉 Automation completed!")
            self.show_alert("IMDB automation completed successfully!")
            
            # Keep browser open briefly
            time.sleep(5)
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Automation failed: {str(e)}")
            return False
        finally:
            if self.driver:
                self.driver.save_screenshot("final_result.png")
                self.driver.quit()
                self.logger.info("🔄 Browser closed")

if __name__ == "__main__":
    automation = IMDBAutomation()
    automation.run_automation()
