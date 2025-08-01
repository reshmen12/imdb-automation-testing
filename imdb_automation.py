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
        """Initialize the IMDB automation class with logging and driver setup"""
        self.setup_logging()
        self.driver = None
        self.wait = None
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('imdb_automation.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def setup_driver(self):
        """Setup Chrome driver with options"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Add more options for better compatibility
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--allow-running-insecure-content")
            chrome_options.add_argument("--disable-extensions")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Set longer timeouts
            self.wait = WebDriverWait(self.driver, 15)
            self.driver.implicitly_wait(10)
            
            self.logger.info("Chrome driver setup successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to setup driver: {str(e)}")
            self.show_alert(f"Driver setup failed: {str(e)}")
            return False
    
    def generate_random_user_data(self):
        """Generate random user data for account creation"""
        random_string = ''.join(random.choices(string.ascii_lowercase, k=8))
        user_data = {
            'first_name': f"Test{random_string.capitalize()}",
            'email': f"test{random_string}@example.com",
            'password': f"Test@{random_string}123"
        }
        self.logger.info(f"Generated user data: {user_data}")
        return user_data
    
    def show_alert(self, message):
        """Show JavaScript alert with custom message"""
        try:
            if self.driver:
                self.driver.execute_script(f"alert('{message}');")
                time.sleep(2)
                self.driver.switch_to.alert.accept()
        except Exception as e:
            self.logger.error(f"Failed to show alert: {str(e)}")
    
    def go_to_imdb(self):
        """Navigate to IMDB homepage"""
        try:
            self.logger.info("Navigating to IMDB homepage...")
            self.driver.get("https://www.imdb.com")
            
            # Wait for page to load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            self.logger.info("Successfully loaded IMDB homepage")
            self.show_alert("Successfully navigated to IMDB!")
            return True
            
        except TimeoutException:
            self.logger.error("Timeout while loading IMDB homepage")
            self.show_alert("Failed to load IMDB homepage - Timeout")
            return False
        except Exception as e:
            self.logger.error(f"Failed to navigate to IMDB: {str(e)}")
            self.show_alert(f"Failed to navigate to IMDB: {str(e)}")
            return False
    
    def click_sign_in(self):
        """Click on the sign in button"""
        try:
            self.logger.info("Looking for sign in button...")
            
            # Wait a bit more for page to fully load
            time.sleep(3)
            
            # Try multiple possible selectors for sign in button with more variations
            sign_in_selectors = [
                "//a[contains(@href, 'signin')]",
                "//a[contains(@href, 'registration')]", 
                "//a[contains(text(), 'Sign In')]",
                "//a[contains(text(), 'Sign in')]",
                "//button[contains(text(), 'Sign In')]",
                "//span[contains(text(), 'Sign in')]",
                ".ipc-button--single-padding",
                "[data-testid='imdb-header-sign-in-link']",
                ".nav__userMenu .ipc-button",
                ".navbar__user .ipc-button",
                "a[href*='signin']",
                "a[href*='registration']"
            ]
            
            sign_in_element = None
            used_selector = None
            
            for selector in sign_in_selectors:
                try:
                    self.logger.info(f"Trying selector: {selector}")
                    if selector.startswith("//"):
                        sign_in_element = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        sign_in_element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    used_selector = selector
                    break
                except TimeoutException:
                    self.logger.debug(f"Selector failed: {selector}")
                    continue
            
            if sign_in_element:
                # Scroll to element to ensure it's visible
                self.driver.execute_script("arguments[0].scrollIntoView(true);", sign_in_element)
                time.sleep(1)
                
                sign_in_element.click()
                self.logger.info(f"Successfully clicked sign in button using selector: {used_selector}")
                self.show_alert("Sign in button clicked!")
                time.sleep(3)
                return True
            else:
                # Try to find any clickable element with sign-in related text
                self.logger.info("Searching for any sign-in related elements...")
                elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Sign') or contains(text(), 'sign') or contains(text(), 'Login') or contains(text(), 'login')]")
                
                if elements:
                    self.logger.info(f"Found {len(elements)} potential sign-in elements")
                    for i, elem in enumerate(elements[:3]):  # Try first 3 elements
                        try:
                            self.logger.info(f"Trying element {i+1}: {elem.text}")
                            elem.click()
                            self.logger.info("Successfully clicked alternative sign-in element")
                            self.show_alert("Alternative sign-in clicked!")
                            time.sleep(3)
                            return True
                        except Exception as e:
                            self.logger.debug(f"Element {i+1} failed: {str(e)}")
                            continue
                
                raise NoSuchElementException("Sign in button not found with any selector")
                
        except Exception as e:
            self.logger.error(f"Failed to click sign in: {str(e)}")
            self.show_alert(f"Failed to click sign in: {str(e)}")
            return False
    
    def create_account(self, user_data):
        """Create a new account with provided user data"""
        try:
            self.logger.info("Starting account creation process...")
            
            # Wait for the sign-in page to load properly
            if not self.wait_for_signin_page():
                self.logger.warning("Sign-in page not properly loaded, but continuing...")
            
            time.sleep(2)
            
            # Log current URL for debugging
            current_url = self.driver.current_url
            self.logger.info(f"Current URL: {current_url}")
            
            # Take a screenshot of the sign-in page for debugging
            try:
                self.driver.save_screenshot("signin_page.png")
                self.logger.info("Screenshot saved as signin_page.png")
            except Exception as e:
                self.logger.debug(f"Failed to save signin screenshot: {str(e)}")
            
            # Look for "Create account" or "Create a new account" link with more selectors
            # Adding the specific selector you found as the first priority
            create_account_selectors = [
                "//*[@id='signin-options']/div/div[2]/a",  # Your specific selector - highest priority
                "//a[contains(text(), 'Create account')]",
                "//a[contains(text(), 'Create a new account')]",
                "//a[contains(text(), 'Create Account')]",
                "//a[contains(text(), 'CREATE ACCOUNT')]",
                "//span[contains(text(), 'Create account')]",
                "//button[contains(text(), 'Create account')]",
                "#signin-options div div a",  # CSS version of your selector
                "#ap_register_link",
                ".auth-switch-link",
                "a[href*='register']",
                "a[href*='signup']",
                "//a[contains(@href, 'register')]",
                "//a[contains(@href, 'signup')]",
                ".create-account-link",
                "[data-testid*='create']",
                "[data-testid*='register']"
            ]
            
            create_account_element = None
            used_selector = None
            
            for selector in create_account_selectors:
                try:
                    self.logger.info(f"Trying create account selector: {selector}")
                    if selector.startswith("//") or selector.startswith("//*"):
                        create_account_element = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        create_account_element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    used_selector = selector
                    self.logger.info(f"✅ Found create account element with selector: {selector}")
                    break
                except TimeoutException:
                    self.logger.debug(f"Create account selector failed: {selector}")
                    continue
            
            if create_account_element:
                # Scroll to element and click with enhanced interaction
                self.driver.execute_script("arguments[0].scrollIntoView(true);", create_account_element)
                time.sleep(1)
                
                # Try multiple click methods for better reliability
                try:
                    # Method 1: Regular click
                    create_account_element.click()
                    self.logger.info(f"✅ Successfully clicked create account link using regular click with selector: {used_selector}")
                except Exception as e1:
                    self.logger.warning(f"Regular click failed: {str(e1)}, trying JavaScript click...")
                    try:
                        # Method 2: JavaScript click (more reliable for some elements)
                        self.driver.execute_script("arguments[0].click();", create_account_element)
                        self.logger.info(f"✅ Successfully clicked create account link using JavaScript click with selector: {used_selector}")
                    except Exception as e2:
                        self.logger.error(f"Both click methods failed: Regular: {str(e1)}, JavaScript: {str(e2)}")
                        raise Exception("Failed to click create account element")
                
                time.sleep(3)
                
                # Verify we moved to a different page or form appeared
                new_url = self.driver.current_url
                if new_url != current_url:
                    self.logger.info(f"✅ Successfully navigated to registration page: {new_url}")
                else:
                    self.logger.info("URL didn't change, checking for registration form on current page...")
                    
            else:
                # Try to find any element with create/register related text
                self.logger.info("Searching for any create account related elements...")
                elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Create') or contains(text(), 'create') or contains(text(), 'Register') or contains(text(), 'register') or contains(text(), 'New') or contains(text(), 'new')]")
                
                if elements:
                    self.logger.info(f"Found {len(elements)} potential create account elements")
                    for i, elem in enumerate(elements[:3]):  # Try first 3 elements
                        try:
                            self.logger.info(f"Trying create element {i+1}: {elem.text}")
                            if elem.is_displayed() and elem.is_enabled():
                                elem.click()
                                self.logger.info("Successfully clicked alternative create account element")
                                time.sleep(3)
                                break
                        except Exception as e:
                            self.logger.debug(f"Create element {i+1} failed: {str(e)}")
                            continue
                else:
                    self.logger.warning("No create account link found, proceeding to look for registration form")
            
            # Wait for registration form to load
            time.sleep(3)
            
            # Fill in the registration form
            self.fill_registration_form(user_data)
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create account: {str(e)}")
            self.show_alert(f"Failed to create account: {str(e)}")
            return False
    
    def fill_registration_form(self, user_data):
        """Fill in the registration form with user data"""
        try:
            self.logger.info("Filling registration form...")
            
            # Log current URL and page title for debugging
            current_url = self.driver.current_url
            page_title = self.driver.title
            self.logger.info(f"Current URL: {current_url}")
            self.logger.info(f"Page title: {page_title}")
            
            # Take a screenshot for debugging
            try:
                self.driver.save_screenshot("registration_page.png")
                self.logger.info("Screenshot saved as registration_page.png")
            except Exception as e:
                self.logger.debug(f"Failed to save screenshot: {str(e)}")
            
            # Find all input fields on the page
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            self.logger.info(f"Found {len(all_inputs)} input fields on the page")
            
            for i, input_field in enumerate(all_inputs):
                try:
                    field_type = input_field.get_attribute("type")
                    field_name = input_field.get_attribute("name")
                    field_id = input_field.get_attribute("id")
                    field_placeholder = input_field.get_attribute("placeholder")
                    self.logger.info(f"Input {i+1}: type='{field_type}', name='{field_name}', id='{field_id}', placeholder='{field_placeholder}'")
                except Exception as e:
                    self.logger.debug(f"Error getting input field info: {str(e)}")
            
            # Enhanced field selectors with more variations
            field_mappings = {
                'name': [
                    '#ap_customer_name', '[name="customerName"]', '[name="name"]', 
                    '#firstName', '[name="firstName"]', '[name="first_name"]',
                    '[placeholder*="name"]', '[placeholder*="Name"]',
                    'input[type="text"]:first-of-type', '.name-field',
                    '[data-testid*="name"]', '[id*="name"]'
                ],
                'email': [
                    '#ap_email', '[name="email"]', '[type="email"]',
                    '[placeholder*="email"]', '[placeholder*="Email"]',
                    '[name="emailAddress"]', '[name="email_address"]',
                    '[data-testid*="email"]', '[id*="email"]',
                    'input[type="email"]'
                ],
                'password': [
                    '#ap_password', '[name="password"]', '[type="password"]',
                    '[placeholder*="password"]', '[placeholder*="Password"]',
                    '[name="passwd"]', '[name="pwd"]',
                    '[data-testid*="password"]', '[id*="password"]',
                    'input[type="password"]:first-of-type'
                ],
                'confirm_password': [
                    '#ap_password_check', '[name="passwordCheck"]', '[name="confirmPassword"]',
                    '[name="confirm_password"]', '[name="password_confirm"]',
                    '[placeholder*="confirm"]', '[placeholder*="Confirm"]',
                    'input[type="password"]:last-of-type',
                    '[data-testid*="confirm"]'
                ]
            }
            
            # Try to fill fields with enhanced logic
            filled_count = 0
            
            # Fill name field
            if self.fill_field_enhanced(field_mappings['name'], user_data['first_name'], "Name"):
                filled_count += 1
            
            # Fill email field
            if self.fill_field_enhanced(field_mappings['email'], user_data['email'], "Email"):
                filled_count += 1
            
            # Fill password field
            if self.fill_field_enhanced(field_mappings['password'], user_data['password'], "Password"):
                filled_count += 1
            
            # Fill confirm password field (if exists)
            if self.fill_field_enhanced(field_mappings['confirm_password'], user_data['password'], "Confirm Password", required=False):
                filled_count += 1
            
            self.logger.info(f"Successfully filled {filled_count} form fields")
            
            if filled_count > 0:
                self.show_alert(f"Registration form filled successfully! ({filled_count} fields)")
                
                # Try to submit the form
                self.submit_registration_form()
            else:
                self.logger.warning("No form fields were filled!")
                self.show_alert("Warning: No form fields found to fill!")
                
                # Try alternative approach - look for any visible input fields
                self.try_alternative_form_filling(user_data)
            
        except Exception as e:
            self.logger.error(f"Failed to fill registration form: {str(e)}")
            self.show_alert(f"Failed to fill registration form: {str(e)}")
    
    def fill_field_enhanced(self, selectors, value, field_name, required=True):
        """Enhanced field filling with better error handling and logging"""
        field_filled = False
        used_selector = None
        
        for selector in selectors:
            try:
                self.logger.debug(f"Trying {field_name} selector: {selector}")
                
                # Try different locator strategies
                if selector.startswith('[') or selector.startswith('.') or selector.startswith('#'):
                    field = self.driver.find_element(By.CSS_SELECTOR, selector)
                else:
                    field = self.driver.find_element(By.XPATH, selector)
                
                # Check if field is visible and interactable
                if field.is_displayed() and field.is_enabled():
                    # Scroll to field
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", field)
                    time.sleep(0.5)
                    
                    # Clear and fill field
                    field.clear()
                    field.send_keys(value)
                    
                    # Verify the value was entered
                    entered_value = field.get_attribute("value")
                    if entered_value == value:
                        self.logger.info(f"✅ Successfully filled {field_name} field with: {value} using selector: {selector}")
                        field_filled = True
                        used_selector = selector
                        break
                    else:
                        self.logger.warning(f"Value mismatch for {field_name}: expected '{value}', got '{entered_value}'")
                else:
                    self.logger.debug(f"{field_name} field not visible/enabled with selector: {selector}")
                    
            except Exception as e:
                self.logger.debug(f"{field_name} selector failed '{selector}': {str(e)}")
                continue
        
        if not field_filled and required:
            self.logger.warning(f"❌ Could not find or fill {field_name} field with any selector")
        elif not field_filled:
            self.logger.info(f"⚠️ Optional {field_name} field not found (this is OK)")
        
        time.sleep(1)  # Small delay between field fills
        return field_filled
    
    def try_alternative_form_filling(self, user_data):
        """Try alternative approach to fill any visible input fields"""
        try:
            self.logger.info("Trying alternative form filling approach...")
            
            # Find all visible input fields
            visible_inputs = []
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            
            for input_field in all_inputs:
                try:
                    if input_field.is_displayed() and input_field.is_enabled():
                        field_type = input_field.get_attribute("type") or "text"
                        if field_type.lower() in ["text", "email", "password"]:
                            visible_inputs.append((input_field, field_type))
                except Exception:
                    continue
            
            self.logger.info(f"Found {len(visible_inputs)} visible input fields")
            
            if len(visible_inputs) >= 2:  # At least email and password
                # Try to fill fields in order
                for i, (field, field_type) in enumerate(visible_inputs):
                    try:
                        if field_type.lower() == "email" or i == 0:  # First field or email field
                            field.clear()
                            field.send_keys(user_data['email'])
                            self.logger.info(f"Filled field {i+1} with email: {user_data['email']}")
                        elif field_type.lower() == "password":
                            field.clear()
                            field.send_keys(user_data['password'])
                            self.logger.info(f"Filled field {i+1} with password")
                        elif field_type.lower() == "text" and i == 0:  # First text field might be name
                            field.clear()
                            field.send_keys(user_data['first_name'])
                            self.logger.info(f"Filled field {i+1} with name: {user_data['first_name']}")
                        
                        time.sleep(1)
                    except Exception as e:
                        self.logger.debug(f"Failed to fill field {i+1}: {str(e)}")
                
                self.show_alert("Alternative form filling completed!")
            else:
                self.logger.warning("Not enough visible input fields found for alternative filling")
                
        except Exception as e:
            self.logger.error(f"Alternative form filling failed: {str(e)}")
    
    def fill_field(self, selectors, value, field_name, required=True):
        """Fill a form field with given value (legacy method - kept for compatibility)"""
        return self.fill_field_enhanced(selectors, value, field_name, required)
    
    def submit_registration_form(self):
        """Submit the registration form"""
        try:
            self.logger.info("Looking for submit button...")
            
            # Enhanced submit button selectors
            submit_selectors = [
                '#continue',
                '[type="submit"]',
                '//button[contains(text(), "Create account")]',
                '//button[contains(text(), "Create Account")]',
                '//button[contains(text(), "CREATE ACCOUNT")]',
                '//input[@value="Create account"]',
                '//input[@value="Create Account"]',
                '.a-button-primary',
                '.submit-button',
                '.register-button',
                '[data-testid*="submit"]',
                '[data-testid*="register"]',
                'button[type="submit"]',
                'input[type="submit"]',
                '.btn-primary',
                '.button-primary'
            ]
            
            submit_button = None
            used_selector = None
            
            for selector in submit_selectors:
                try:
                    self.logger.debug(f"Trying submit selector: {selector}")
                    if selector.startswith("//"):
                        submit_button = self.wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    else:
                        submit_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    used_selector = selector
                    break
                except TimeoutException:
                    continue
            
            if submit_button:
                # Scroll to submit button
                self.driver.execute_script("arguments[0].scrollIntoView(true);", submit_button)
                time.sleep(1)
                
                submit_button.click()
                self.logger.info(f"Clicked submit button using selector: {used_selector}")
                self.show_alert("Registration form submitted!")
                time.sleep(3)
            else:
                # Try to find any button that might be a submit button
                self.logger.info("Looking for any submit-like buttons...")
                buttons = self.driver.find_elements(By.TAG_NAME, "button")
                inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
                
                all_clickable = buttons + inputs
                self.logger.info(f"Found {len(all_clickable)} clickable elements")
                
                for i, element in enumerate(all_clickable):
                    try:
                        element_text = element.text or element.get_attribute("value") or ""
                        element_type = element.get_attribute("type") or ""
                        self.logger.info(f"Clickable element {i+1}: text='{element_text}', type='{element_type}'")
                        
                        # Look for submit-like text
                        if any(keyword in element_text.lower() for keyword in ['submit', 'create', 'register', 'continue', 'next', 'sign up']):
                            if element.is_displayed() and element.is_enabled():
                                element.click()
                                self.logger.info(f"Clicked alternative submit button: {element_text}")
                                self.show_alert("Alternative submit button clicked!")
                                time.sleep(3)
                                return
                    except Exception as e:
                        self.logger.debug(f"Failed to click element {i+1}: {str(e)}")
                        continue
                
                self.logger.warning("Could not find any submit button")
                self.show_alert("Warning: No submit button found!")
                
        except Exception as e:
            self.logger.error(f"Failed to submit registration form: {str(e)}")
            self.show_alert(f"Failed to submit form: {str(e)}")
    
    def debug_current_page(self):
        """Debug method to analyze current page content"""
        try:
            current_url = self.driver.current_url
            page_title = self.driver.title
            
            self.logger.info("=" * 60)
            self.logger.info("PAGE DEBUG INFORMATION")
            self.logger.info("=" * 60)
            self.logger.info(f"Current URL: {current_url}")
            self.logger.info(f"Page Title: {page_title}")
            
            # Find all links on the page
            links = self.driver.find_elements(By.TAG_NAME, "a")
            self.logger.info(f"Found {len(links)} links on the page")
            
            sign_in_links = []
            for link in links[:20]:  # Check first 20 links
                try:
                    link_text = link.text.strip()
                    link_href = link.get_attribute("href") or ""
                    if any(keyword in link_text.lower() for keyword in ['sign', 'login', 'account']):
                        sign_in_links.append(f"Text: '{link_text}' | Href: {link_href}")
                except Exception:
                    continue
            
            self.logger.info("Sign-in related links found:")
            for link_info in sign_in_links[:10]:  # Show first 10
                self.logger.info(f"  - {link_info}")
            
            # Find all forms on the page
            forms = self.driver.find_elements(By.TAG_NAME, "form")
            self.logger.info(f"Found {len(forms)} forms on the page")
            
            # Find all input fields
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            self.logger.info(f"Found {len(inputs)} input fields on the page")
            
            for i, input_field in enumerate(inputs[:10]):  # Show first 10
                try:
                    field_type = input_field.get_attribute("type") or "text"
                    field_name = input_field.get_attribute("name") or ""
                    field_id = input_field.get_attribute("id") or ""
                    field_placeholder = input_field.get_attribute("placeholder") or ""
                    is_visible = input_field.is_displayed()
                    self.logger.info(f"  Input {i+1}: type='{field_type}', name='{field_name}', id='{field_id}', placeholder='{field_placeholder}', visible={is_visible}")
                except Exception as e:
                    self.logger.debug(f"Error getting input info: {str(e)}")
            
            self.logger.info("=" * 60)
            
        except Exception as e:
            self.logger.error(f"Debug failed: {str(e)}")
    
    def wait_for_signin_page(self):
        """Wait for and verify we're on the sign-in page"""
        try:
            self.logger.info("Waiting for sign-in page to load...")
            
            # Wait for sign-in page indicators
            signin_indicators = [
                "#signin-options",
                ".signin-form",
                "form[name='signIn']",
                "#ap_email",
                "#ap_password"
            ]
            
            for indicator in signin_indicators:
                try:
                    element = self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, indicator)))
                    self.logger.info(f"✅ Sign-in page loaded - found indicator: {indicator}")
                    return True
                except TimeoutException:
                    continue
            
            # Check URL as fallback
            current_url = self.driver.current_url.lower()
            if 'signin' in current_url or 'registration' in current_url or 'login' in current_url:
                self.logger.info(f"✅ Sign-in page detected by URL: {current_url}")
                return True
            
            self.logger.warning("Could not confirm sign-in page loaded")
            return False
            
        except Exception as e:
            self.logger.error(f"Error waiting for sign-in page: {str(e)}")
            return False
    
    def run_automation(self):
        """Main method to run the complete automation"""
        try:
            self.logger.info("Starting IMDB automation test...")
            
            # Setup driver
            if not self.setup_driver():
                return False
            
            # Generate user data
            user_data = self.generate_random_user_data()
            
            # Step 1: Go to IMDB
            if not self.go_to_imdb():
                return False
            
            # Debug current page
            self.debug_current_page()
            time.sleep(2)
            
            # Step 2: Click sign in
            if not self.click_sign_in():
                self.logger.warning("Sign in failed, but continuing to check for registration form...")
                # Even if sign-in fails, let's see if we can find a registration form
            
            # Debug current page after sign in attempt
            self.debug_current_page()
            time.sleep(2)
            
            # Step 3: Create account with automatic values
            if not self.create_account(user_data):
                self.logger.warning("Account creation had issues, but test will continue...")
            
            self.logger.info("IMDB automation completed!")
            self.show_alert("IMDB automation test completed!")
            
            # Keep browser open for inspection
            self.logger.info("Keeping browser open for 10 seconds for inspection...")
            time.sleep(10)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Automation failed: {str(e)}")
            self.show_alert(f"Automation failed: {str(e)}")
            return False
        
        finally:
            if self.driver:
                try:
                    # Take a final screenshot
                    self.driver.save_screenshot("final_state.png")
                    self.logger.info("Final screenshot saved as final_state.png")
                except Exception:
                    pass
                
                self.driver.quit()
                self.logger.info("Browser closed")

if __name__ == "__main__":
    automation = IMDBAutomation()
    automation.run_automation()
