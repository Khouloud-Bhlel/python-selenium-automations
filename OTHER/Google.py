import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys 

FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfTa1aVD0TPtuTtaR4Tfw3HowJcRjvcxdLHfauX-43YcEq4gw/viewform"


chrome_options = Options()
chrome_options.add_argument("--lang=en-US")
# ----------------------------------------------------
chrome_options.add_experimental_option("detach", True)

driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 15) 

def fill_page_one():
    """Fills out the first page of the Google Form using specified locators."""
    print("Filling out page 1...")
    try:
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@aria-labelledby='i1 i4']"))).send_keys("Ben hlel")
        driver.find_element(By.XPATH, "//input[@aria-labelledby='i6 i9']").send_keys("Khouloud")
        female_radio_button = driver.find_element(By.XPATH, "//div[@role='radio' and @aria-label='Female']")
        female_radio_button.click()
        driver.find_element(By.XPATH, "//input[@aria-labelledby='i22 i25']").send_keys("24")
        software_engineer_checkbox = driver.find_element(By.XPATH, "//div[@role='checkbox' and @aria-label='Software engineer']")
        software_engineer_checkbox.click()
        
        next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@role='button'][.//span[text()='التالي']]")))
        next_button.click()

        print("Page 1 filled successfully.")
    except Exception as e:
        print(f"An error occurred on page 1: {e}")

def fill_page_two():
    """Fills out the second page of the Google Form."""
    print("Filling out page 2...")
    try:
        time.sleep(3)
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='date']")))
        date_input = driver.find_element(By.CSS_SELECTOR, "input[type='date']")
        wait.until(EC.element_to_be_clickable(date_input)) 
        date_input.send_keys("06192001")
        time.sleep(0.5)

        submit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@role='button'][.//span[text()='إرسال']]")))
        wait.until(EC.visibility_of(submit_button))
        submit_button.click()

        print("Page 2 filled successfully.")

    except Exception as e:
        print(f"An error occurred on page 2: {e}")


# --- MAIN EXECUTION ---
try:
    print("Starting Google Form automation...")
    driver.get(FORM_URL)
    driver.maximize_window()
    
    fill_page_one()
    fill_page_two()
    
    wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Your response has been recorded')]")))
    print("Form submitted successfully!")

except Exception as e:
    print(f"An unexpected error occurred during the process: {e}")
finally:
    print("Script finished.")
    time.sleep(5)
    driver.quit()
