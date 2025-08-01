from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException, NoSuchFrameException, NoSuchWindowException
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('imdb_automation.log'),
        logging.StreamHandler()
    ]
)

logging.info("Starting IMDB automation script")

def switch_to_frame_if_needed(driver, wait, locator):
    """
    Helper function to find element, switching to frames if necessary
    Returns the element if found, None if not found in any frame
    """
    if not is_driver_available(driver):
        return None
        
    # First try to find element in main content (default frame)
    try:
        driver.switch_to.default_content()
        element = wait.until(EC.presence_of_element_located(locator))
        logging.info("Element found in main content")
        return element
    except TimeoutException:
        logging.info("Element not found in main content, checking frames...")
    
    # Get all frames/iframes on the page
    try:
        frames = driver.find_elements(By.TAG_NAME, "iframe") + driver.find_elements(By.TAG_NAME, "frame")
    except:
        return None
    
    for i, frame in enumerate(frames):
        try:
            driver.switch_to.frame(frame)
            element = wait.until(EC.presence_of_element_located(locator))
            logging.info(f"Element found in frame {i}")
            return element
        except (TimeoutException, NoSuchFrameException):
            driver.switch_to.default_content()
            continue
        except Exception as e:
            logging.warning(f"Error switching to frame {i}: {e}")
            driver.switch_to.default_content()
            continue
    
    driver.switch_to.default_content()
    return None

def ensure_main_content(driver):
    try:
        # Check if driver window is still available
        if not is_driver_available(driver):
            return False
        driver.switch_to.default_content()
        logging.info("Switched to main content")
        return True
    except Exception as e:
        logging.warning(f"Error switching to main content: {e}")
        return False

def is_driver_available(driver):
    """Check if the driver window is still available"""
    try:
        # Try to get the current window handle - this will fail if window is closed
        driver.current_window_handle
        return True
    except (NoSuchWindowException, WebDriverException):
        return False

def safe_screenshot(driver, filename):
    """Safely take a screenshot, handling closed window errors"""
    try:
        if is_driver_available(driver):
            driver.save_screenshot(filename)
            print(f"Screenshot saved: {filename}")
            logging.info(f"Screenshot saved: {filename}")
            return True
        else:
            logging.warning(f"Cannot take screenshot {filename} - browser window closed")
            return False
    except Exception as e:
        logging.warning(f"Error taking screenshot {filename}: {e}")
        return False

def safe_quit(driver):
    """Safely quit the driver, handling already closed windows"""
    try:
        if is_driver_available(driver):
            driver.quit()
            logging.info("Browser closed successfully")
        else:
            logging.info("Browser was already closed")
    except Exception as e:
        logging.warning(f"Error closing browser: {e}")

def safe_page_source(driver, filename):
    """Safely save page source, handling closed window errors"""
    try:
        if is_driver_available(driver):
            with open(filename, "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print(f"Page source saved as: {filename}")
            logging.info(f"Page source saved as: {filename}")
            return True
        else:
            logging.warning(f"Cannot save page source {filename} - browser window closed")
            return False
    except Exception as e:
        logging.warning(f"Error saving page source {filename}: {e}")
        return False

try:
    # Set up Chrome options for better stability
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--remote-debugging-port=9222")
    
    driver = webdriver.Chrome(options=chrome_options)
    logging.info("Chrome browser initialized")

    driver.maximize_window()
    logging.info("Browser window maximized")

    driver.get("https://www.imdb.com/")
    logging.info("Navigated to IMDB website")
    
    wait = WebDriverWait(driver, 10)
    
except WebDriverException as e:
    logging.error(f"Failed to initialize browser or navigate to website: {e}")
    exit(1)
except Exception as e:
    logging.error(f"Unexpected error during browser setup: {e}")
    exit(1)

try:
    # Ensure we're in main content before searching
    ensure_main_content(driver)
    
    # Wait for search input field to be present and interactable
    # First try to find it in main content, then check frames if needed
    search_locator = (By.CSS_SELECTOR, "#suggestion-search")
    search_input = switch_to_frame_if_needed(driver, wait, search_locator)
    
    if search_input is None:
        # If frame switching didn't work, try direct approach
        search_input = wait.until(EC.element_to_be_clickable(search_locator))
    
    search_input.send_keys("The Fantastic Four")
    logging.info("Entered 'The Fantastic Four' in search box")

    # Verify the input value (make sure we're in the right frame)
    search_input_verify = driver.find_element(*search_locator)
    assert search_input_verify.get_attribute("value") == "The Fantastic Four", "Search input does not contain expected text"
    print("Assertion passed: Search input contains 'The Fantastic Four'")
    logging.info("Search input validation passed")
    
    # Switch back to main content for subsequent operations
    ensure_main_content(driver)
except TimeoutException:
    logging.error("Timeout: Search input field not found within 10 seconds")
    safe_screenshot(driver, "error_search_timeout.png")
    safe_quit(driver)
    exit(1)
except NoSuchElementException:
    logging.error("Search input field not found on the page")
    safe_screenshot(driver, "error_search_not_found.png")
    safe_quit(driver)
    exit(1)
except AssertionError as e:
    logging.error(f"Search input validation failed: {e}")
    safe_screenshot(driver, "error_assertion_failed.png")
    safe_quit(driver)
    exit(1)
except Exception as e:
    logging.error(f"Unexpected error during search input: {e}")
    safe_screenshot(driver, "error_search_unexpected.png")
    safe_quit(driver)
    exit(1)

try:
    # Take screenshot after search
    safe_screenshot(driver, "search_completed.png")

    if is_driver_available(driver):
        driver.execute_script("alert('Search completed for The Fantastic Four!');")
        logging.info("JavaScript alert created")

        time.sleep(3)
        logging.info("Waited 3 seconds for alert")
except Exception as e:
    logging.error(f"Error taking screenshot or creating alert: {e}")
    safe_screenshot(driver, "error_screenshot_alert.png")
    safe_quit(driver)
    exit(1)

try:
    if is_driver_available(driver):
        alert = driver.switch_to.alert
        logging.info("Switched to alert")

        alert.accept()
        logging.info("Alert accepted")

        # Take screenshot after alert is handled
        safe_screenshot(driver, "alert_handled.png")
except Exception as e:
    logging.error(f"Error handling alert: {e}")
    safe_screenshot(driver, "error_alert_handling.png")
    safe_quit(driver)
    exit(1)

try:
    # Ensure we're in main content before looking for Sign In button
    ensure_main_content(driver)
    
    # Try multiple selectors for Sign In button
    signin_selectors = [
        (By.XPATH, "//a[contains(@class, 'ipc-btn') and .//span[contains(text(), 'Sign In')]]"),
        (By.XPATH, "//a[contains(@class, 'ipc-btn') and .//span[contains(text(), 'Sign in')]]"),
        (By.XPATH, "//button[contains(text(), 'Sign in')]"),
        (By.XPATH, "//a[contains(text(), 'Sign in')]"),
        (By.CSS_SELECTOR, "[data-testid='signin-button']"),
        (By.LINK_TEXT, "Sign In"),
        (By.PARTIAL_LINK_TEXT, "Sign")
    ]
    
    signin_button = None
    for selector in signin_selectors:
        try:
            signin_button = switch_to_frame_if_needed(driver, WebDriverWait(driver, 5), selector)
            if signin_button:
                logging.info(f"Found Sign In button with selector: {selector}")
                break
        except:
            continue
    
    if signin_button is None:
        # Try one more time with a broader search
        try:
            signin_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), 'Sign') and contains(text(), 'in') or contains(text(), 'In')]")))
        except:
            logging.warning("Could not find Sign In button with any selector")
            safe_screenshot(driver, "signin_not_found_debug.png")
    
    if signin_button:
        signin_button.click()
        logging.info("Clicked Sign In button")
        ensure_main_content(driver)
        safe_screenshot(driver, "signin_clicked.png")
    else:
        logging.warning("Skipping Sign In button click - button not found")
        safe_screenshot(driver, "signin_skipped.png")
        
except (TimeoutException, NoSuchFrameException):
    logging.error("Timeout or frame error: Sign In button not found within 10 seconds")
    ensure_main_content(driver)
    safe_screenshot(driver, "error_signin_timeout.png")
    # Don't exit, continue with the rest of the script
except NoSuchElementException:
    logging.error("Sign In button not found on the page")
    ensure_main_content(driver)
    safe_screenshot(driver, "error_signin_not_found.png")
    # Don't exit, continue with the rest of the script
except Exception as e:
    logging.error(f"Error clicking Sign In button: {e}")
    ensure_main_content(driver)
    safe_screenshot(driver, "error_signin_click.png")
    # Don't exit, continue with the rest of the script

try:
    # Ensure we're in main content for navigation
    if not ensure_main_content(driver):
        raise Exception("Cannot access main content - browser may be closed")
    
    if is_driver_available(driver):
        driver.back()
        logging.info("Navigated back to previous page")

        time.sleep(3)  # Reduced sleep time
        logging.info("Waited 3 seconds")

        # Make sure we're in main content before taking final screenshot
        ensure_main_content(driver)
        
        # Take final screenshot before quitting
        safe_screenshot(driver, "final_state.png")

        # Save the page source as HTML (from main content)
        safe_page_source(driver, "page_source.html")

except Exception as e:
    logging.error(f"Error during final steps: {e}")
    if ensure_main_content(driver):
        safe_screenshot(driver, "error_final_steps.png")
finally:
    safe_quit(driver)
    logging.info("Script completed")
       