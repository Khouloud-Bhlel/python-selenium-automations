import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# --- CONFIGURATION ---
# Your GitHub username and password
GITHUB_USERNAME = "*****************"
GITHUB_PASSWORD = "***********"

# !! ACTION REQUIRED !!
# Before running, update this variable with the 6-digit code from your authenticator app.
TWO_FACTOR_CODE = "******" 

# The text you want to add to your README
new_content_to_add = """
### ✨ New Opportunity

work on Algo Leap Solutions / Advancing Trade S.p.A. (Italy) start from 25/06/2025 as a SOFTWER DEVOLOPER
- Database developed : create tables , procedures,functions,triggers,views in mysql server managment .
- integration Vozitel APIS using C# and .NET .
- SELENIUM automations suing python .
- full stack application (backend , frontend).

"""

# --- SCRIPT START ---

# Keeps the browser window open after the script finishes
chrome_options = Options()
chrome_options.add_experimental_option("detach", True)
driver = webdriver.Chrome(options=chrome_options)
wait = WebDriverWait(driver, 20) # Increased wait time for page loads

def login_to_github():
    """Navigates to GitHub, logs the user in, and enters the 2FA code from the variable."""
    print("Navigating to GitHub login page...")
    driver.get("https://github.com/login")
    driver.maximize_window()

    # Wait for login fields to be present and enter credentials
    wait.until(EC.presence_of_element_located((By.ID, "login_field"))).send_keys(GITHUB_USERNAME)
    driver.find_element(By.ID, "password").send_keys(GITHUB_PASSWORD)
    driver.find_element(By.NAME, "commit").click()

    # --- Automated 2FA Handling ---
    try:
        # Wait for the 2FA input field to appear.
        otp_field = wait.until(EC.presence_of_element_located((By.ID, "app-otp")))
        print("2FA screen detected. Entering code from script...")
        
        # Enter the code from the TWO_FACTOR_CODE variable
        otp_field.send_keys(TWO_FACTOR_CODE)
        
        # The verify button might not have a unique id, so we find it by its type
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    except TimeoutException:
        # This will happen if the 2FA page doesn't load (e.g., 2FA is not enabled or login failed)
        print("2FA screen not detected. Assuming login is successful or 2FA is not enabled.")

    # Wait until the user's profile icon is visible, indicating a successful login
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "avatar-user")))
    print("Login successful!")


def edit_readme():
    """Navigates to the README edit page and adds the new content."""
    # This URL directly opens the README in edit mode
    readme_edit_url = "https://github.com/Khouloud-Bhlel/Khouloud-Bhlel/edit/master/README.md"
    print(f"Navigating to README edit page: {readme_edit_url}")
    driver.get(readme_edit_url)

    # Wait for the textarea with the file content to be ready
    editor_textarea = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cm-content")))

    # This JS execution is a more reliable way to get the full, raw text
    existing_content = driver.execute_script("return arguments[0].cmView.view.state.doc.toString()", editor_textarea)

    # --- MODIFIED SECTION ---
    # Define the line to insert the new content after
    split_marker = "**6+ months** professional experience as a **Full Stack Developer ** at **Proservices Training Company**"
    
    if split_marker in existing_content:
        # Split the content at the marker
        parts = existing_content.split(split_marker, 1)
        
        # Reconstruct the content, inserting the new opportunity AFTER the marker
        final_content = parts[0] + split_marker + "\n\n" + new_content_to_add.strip() + "\n\n" + parts[1].strip()

        # Use JavaScript to set the editor's content directly
        driver.execute_script("arguments[0].cmView.view.dispatch({changes: {from: 0, to: arguments[0].cmView.view.state.doc.length, insert: arguments[1]}})", editor_textarea, final_content)
        
        print("New content has been added to the editor.")

        # Commit the changes
        commit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Commit changes')]")))
        commit_button.click()

        # On the commit details page, click the final commit button
        final_commit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Commit changes')]")))
        final_commit_button.click()

        print("Successfully committed the changes to README.md!")
    else:
        print(f"Error: Could not find the split marker line in the README: '{split_marker}'")


# --- MAIN EXECUTION ---
try:
    # This now correctly checks if the code is the default placeholder
    if TWO_FACTOR_CODE == "000000":
        print("Please update the TWO_FACTOR_CODE variable in the script with your current 2FA code.")
    else:
        login_to_github()
        edit_readme()
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    # The browser will remain open due to the "detach" option.
    print("Script finished.")
