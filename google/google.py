from concurrent.futures import wait
import time
import csv
import os
import logging
from datetime import date, datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from dotenv import load_dotenv
from db_helper import DatabaseHelper

load_dotenv()

# Configure logging
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f'log_file_{datetime.now().strftime("%d-%m-%Y(%H-%M-%S)")}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()  # Also display in console
    ]
)
logger = logging.getLogger(__name__)

FORM_URL = os.getenv('FORM_URL')
CSV_FILE_PATH = os.getenv('CSV_FILE_PATH')
MAX_RETRIES = 3

chrome_options = Options()
chrome_options.add_argument("--lang=en-US")
chrome_options.add_experimental_option("detach", True)

# Initialize database helper
db_helper = DatabaseHelper()

def load_csv_data(csv_file_path):
    data = []
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for i, row in enumerate(reader):
                row['csv_index'] = i  
                data.append(row)
        return data
    except Exception as e:
        logger.error(f"Error loading CSV data: {e}")
        return []

def update_csv_status(csv_index, status, error_message="", retry_count=0):
    try:
        data = []
        with open(CSV_FILE_PATH, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
        
        if csv_index < len(data):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data[csv_index]['status'] = status
            data[csv_index]['date'] = timestamp if status == 'success' else data[csv_index].get('date', '')
            data[csv_index]['erreur'] = error_message
            if 'retry_count' not in data[csv_index]:
                data[csv_index]['retry_count'] = str(retry_count)
            else:
                data[csv_index]['retry_count'] = str(retry_count)
        
        fieldnames = ['first_name', 'last_name', 'gender', 'age', 'profession', 'birth_date', 'status', 'date', 'erreur', 'retry_count']
        
        with open(CSV_FILE_PATH, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            
            for row in data:
                for field in fieldnames:
                    if field not in row:
                        row[field] = ''
                writer.writerow(row)
                
        logger.info(f"Updated CSV row {csv_index} with status: {status}")
        
    except Exception as e:
        logger.error(f"Error updating CSV: {e}")

def sync_csv_to_database():
    data = load_csv_data(CSV_FILE_PATH)
    if not data:
        logger.warning("No CSV data to sync")
        return []
    
    synced_entries = []
    logger.info(f"Syncing {len(data)} entries from CSV to database...")
    
    for csv_row in data:
        try:
            existing_entries = db_helper.get_all_entries()
            existing_entry = None
            
            for entry in existing_entries:
                if (entry['first_name'] == csv_row['first_name'] and 
                    entry['last_name'] == csv_row['last_name']):
                    existing_entry = entry
                    break
            
            if existing_entry:
                db_id = existing_entry['id']
                status = csv_row.get('status', 'pending') or 'pending'
                error_msg = csv_row.get('erreur', '') or ''
                retry_count_str = csv_row.get('retry_count', '') or '0'
                retry_count = int(retry_count_str) if retry_count_str.strip() else 0
                
                db_helper.update_submission_status(db_id, status, error_msg, retry_count)
                entry = db_helper.get_entry_by_id(db_id)
                entry['csv_index'] = csv_row['csv_index']
                synced_entries.append(entry)
            else:
                record_id = db_helper.insert_entry(csv_row)
                entry = db_helper.get_entry_by_id(record_id)
                entry['csv_index'] = csv_row['csv_index']
                synced_entries.append(entry)
                
        except Exception as e:
            logger.error(f"Error syncing entry {csv_row.get('first_name', 'Unknown')}: {e}")
    
    logger.info(f"Successfully synced {len(synced_entries)} entries")
    return synced_entries

def get_pending_entries():
    entries = sync_csv_to_database()
    pending = []
    
    for entry in entries:
        status = (entry.get('status') or '').strip()
        retry_count = entry.get('retry_count', 0)
        
        if not status or status == 'pending' or (status == 'error' and retry_count < MAX_RETRIES):
            pending.append(entry)
    
    return pending

def fill_page_one(driver, wait, row_data):
    try:
        wait.until(EC.presence_of_element_located((By.XPATH, "//input[@aria-labelledby='i1 i4']"))).send_keys(row_data['last_name'])
        time.sleep(0.5)
        driver.find_element(By.XPATH, "//input[@aria-labelledby='i6 i9']").send_keys(row_data['first_name'])
        time.sleep(0.5)
        
        if row_data['gender'].lower() == 'female':
            gender_button = driver.find_element(By.XPATH, "//div[@role='radio' and @aria-label='Female']")
        else:
            gender_button = driver.find_element(By.XPATH, "//div[@role='radio' and @aria-label='Male']")
        gender_button.click()
        time.sleep(0.5)
        
        driver.find_element(By.XPATH, "//input[@aria-labelledby='i22 i25']").send_keys(row_data['age'])
        time.sleep(0.5)
        
        profession_mapping = {
            'Software engineer': 'Software engineer',
            'Mechanical engineer': 'Mechanical engineer',
            'None of the above': 'None of the above'
        }
        
        professions_to_select = row_data['profession'].split('/')

        for profession in professions_to_select:
            profession = profession.strip()
            mapped_profession = profession_mapping.get(profession, 'None of the above')
            
            try:
                profession_checkbox = driver.find_element(By.XPATH, f"//div[@role='checkbox' and @aria-label='{mapped_profession}']")
                profession_checkbox.click()
                time.sleep(0.5)
                logger.info(f"Selected profession: {mapped_profession} (original: {profession})")
            except Exception as e:
                logger.error(f"Error selecting profession '{mapped_profession}' (original: '{profession}'): {e}")

        next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@role='button'][.//span[text()='التالي']]")))
        next_button.click()
        time.sleep(0.5)

        return True
    except Exception as e:
        return False

def fill_page_two(driver, wait, row_data):
    try:

        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='date']")))
        date_input = driver.find_element(By.CSS_SELECTOR, "input[type='date']")
        
        # Convert date format from MMDDYYYY
        birth_date = row_data['birth_date']
        if len(birth_date) == 8:  # MMDDYYYY format
            month = birth_date[:2]
            day = birth_date[2:4]
            year = birth_date[4:]
            formatted_date = f"{month}-{day}--{year}"
        else:
            formatted_date = birth_date  # Use as is if already formatted
        
        logger.info(f"Setting birth date: {formatted_date} (original: {birth_date})")
        date_input.send_keys(formatted_date)
        time.sleep(0.5)

        submit_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@role='button'][.//span[text()='إرسال']]")))
        wait.until(EC.visibility_of(submit_button))
        submit_button.click()
        return True

    except Exception as e:
        logger.error(f"An error occurred on page 2: {e}")
        return False

def process_single_entry(driver, wait, entry_data, max_retries=MAX_RETRIES):
    record_id = entry_data['id']
    csv_index = entry_data['csv_index']
    current_retry = entry_data.get('retry_count', 0)
    
    for attempt in range(current_retry, max_retries):
        logger.info(f"Attempt {attempt + 1}/{max_retries} for {entry_data['first_name']} {entry_data['last_name']}")
        
        try:
            logger.info(f"Opening form for {entry_data['first_name']} {entry_data['last_name']}...")
            driver.get(FORM_URL)
            
            if not fill_page_one(driver, wait, entry_data):
                error_msg = "Error on page 1"
                logger.error(f"[X] {error_msg}")
                # Update both database and CSV
                db_helper.update_submission_status(record_id, 'error', error_msg, attempt + 1)
                update_csv_status(csv_index, 'error', error_msg, attempt + 1)
                time.sleep(2)
                continue
            
            if not fill_page_two(driver, wait, entry_data):
                error_msg = "Error on page 2"
                logger.error(f"[X] {error_msg}")
                # Update both database and CSV
                db_helper.update_submission_status(record_id, 'error', error_msg, attempt + 1)
                update_csv_status(csv_index, 'error', error_msg, attempt + 1)
                time.sleep(2)
                continue
            
            # Check for success message
            try:
                wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'لقد تم تسجيل ردك.')]")))
                # Update both database and CSV
                db_helper.update_submission_status(record_id, 'success', '', attempt + 1)
                update_csv_status(csv_index, 'success', '', attempt + 1)
                logger.info("[OK] Form submitted successfully!")
                return True
            except Exception:
                # Fallback to English message
                try:
                    wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Your response has been recorded')]")))
                    # Update both database and CSV
                    db_helper.update_submission_status(record_id, 'success', '', attempt + 1)
                    update_csv_status(csv_index, 'success', '', attempt + 1)
                    logger.info("[OK] Form submitted successfully!")
                    return True
                except Exception as e:
                    error_msg = f"Success message not found: {e}"
                    logger.error(f"[X] {error_msg}")
                    # Update both database and CSV
                    db_helper.update_submission_status(record_id, 'error', error_msg, attempt + 1)
                    update_csv_status(csv_index, 'error', error_msg, attempt + 1)
                    time.sleep(2)
                    continue

        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            logger.error(f"[X] {error_msg}")
            # Update both database and CSV
            db_helper.update_submission_status(record_id, 'error', error_msg, attempt + 1)
            update_csv_status(csv_index, 'error', error_msg, attempt + 1)
            continue
        finally:
            time.sleep(1)
    
    # Return False if all attempts failed
    logger.error(f"[X] All {max_retries} attempts failed for {entry_data['first_name']} {entry_data['last_name']}")
    return False

def main():
    logger.info("Starting Google Form Automation")
    
    pending_entries = get_pending_entries()
    
    if not pending_entries:
        logger.info("No pending entries to process")
        # Show statistics
        stats = db_helper.get_statistics()
        logger.info(f"--- Current Statistics ---")
        logger.info(f"Total entries: {stats['total']}")
        logger.info(f"Successful: {stats['success']}")
        logger.info(f"Failed: {stats['error']}")
        logger.info(f"Pending: {stats['pending']}")
        logger.info(f"Success rate: {stats['success_rate']:.1f}%")
        return
    
    logger.info(f"Found {len(pending_entries)} pending entries to process")
    
    # Initialize driver once for all entries
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 10)
    driver.maximize_window()
    
    successful_submissions = 0
    failed_submissions = 0
    
    try:
        for entry in pending_entries:
            logger.info(f"--- Processing {entry['first_name']} {entry['last_name']} ---")
            logger.info(f"Previous attempts: {entry['retry_count']}")
            
            if process_single_entry(driver, wait, entry):
                successful_submissions += 1
                logger.info(f"[OK] Successfully processed {entry['first_name']} {entry['last_name']}")
            else:
                failed_submissions += 1
                logger.error(f"[X] Failed to process {entry['first_name']} {entry['last_name']}")
            
            # Add delay between submissions
            if pending_entries.index(entry) < len(pending_entries) - 1:
                logger.info("Waiting 0.5 seconds before next submission...")
                time.sleep(0.5)
    
    finally:
        # Always quit the driver at the end
        try:
            driver.quit()
            logger.info("Browser closed.")
        except:
            pass
    
    # Final statistics
    stats = db_helper.get_statistics()
    logger.info(f"--- Final Summary ---")
    logger.info(f"Processed in this run: {len(pending_entries)}")
    logger.info(f"Successful in this run: {successful_submissions}")
    logger.info(f"Failed in this run: {failed_submissions}")
    logger.info(f"--- Overall Statistics ---")
    logger.info(f"Total entries: {stats['total']}")
    logger.info(f"Total successful: {stats['success']}")
    logger.info(f"Total failed: {stats['error']}")
    logger.info(f"Still pending: {stats['pending']}")
    logger.info(f"Overall success rate: {stats['success_rate']:.1f}%")
    logger.info("Google Form Automation completed")

if __name__ == "__main__":
    main()
