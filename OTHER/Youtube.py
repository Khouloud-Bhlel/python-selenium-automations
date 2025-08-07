from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

chrome_options = Options()
chrome_options.add_experimental_option("detach", True)

driver = webdriver.Chrome(options=chrome_options)

driver.get("https://www.selenium.dev/selenium/docs/api/java/org/openqa/selenium/Alert.html")

driver.maximize_window()


trigger_alert_button = driver.find_element(By.ID, "alertButton")  # Adjust locator as needed

alert = driver.switch_to.alert

print("Alert text:", alert.text)

alert.accept()
trigger_alert_button.click()
# import time
# time.sleep(5)  # Wait for 5 seconds
# driver.quit()