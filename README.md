# Google Form Automation with Python and Selenium

This repository contains a suite of Python scripts that demonstrate web automation using the Selenium library. The primary project is a robust tool for automating Google Form submissions, complete with database tracking, retry logic, and comprehensive error handling. It also includes several other standalone scripts that showcase different Selenium functionalities.

## Features

-   **Database Storage**: All submission data, statuses, timestamps, and retry counts are stored in a local SQLite database (`form_submissions.db`).
-   **Retry Logic**: The main script automatically retries failed submissions up to a configurable number of attempts.
-   **CSV Integration**: Data for form submission is loaded from a CSV file, whose path is specified in the environment variables.
-   **Comprehensive Logging**: Detailed logs track submission status, error messages, and retry attempts to a file.
-   **Resume Capability**: The main script can resume processing from where it left off, skipping already successful entries.
-   **Statistics**: A separate script provides detailed statistics on the submissions.

## File Structure

The project is organized into two main folders, `google` and `other`, with the following structure:

```
├── google/
│   ├── .env                    # Environment variables for configuration
│   ├── clear_db.py             # Script to clear the database
│   ├── config.py               # Application configuration settings
│   ├── db_helper.py            # Helper class for database operations
│   ├── form_data.csv           # CSV file containing data for submissions
│   ├── form_submissions.db     # SQLite database file
│   ├── google.py               # Main script for Google Form automation
│   ├── view.py                 # Script to view database contents and statistics
│
├── other/
│   ├── Github.py               # Example script for GitHub automation
│   ├── Google.py               # Another example script for Google Forms
│   ├── README.md               # The original README file
│   ├── Selenium Python.txt     # Notes and code snippets for Selenium
│   ├── submission_log.csv      # Log file for submissions
│   ├── Youtube.py              # Example script for YouTube automation
│
└── README.md                   # This file
```

## Setup

### 1. Install Dependencies

You need to have Python and a web driver (e.g., ChromeDriver) installed.

To install the necessary Python libraries, run the following command:

```bash
pip install selenium python-dotenv
```

### 2. Configure Environment Variables

Create a `.env` file in the `google` directory with the following variables:

```ini
# The URL of the Google Form to be automated
FORM_URL=[https://docs.google.com/forms/d/e/1FAIpQLSfTa1aVD0TPtuTtaR4Tfw3HowJcRjvcxdLHfauX-43YcEq4gw/viewform](https://docs.google.com/forms/d/e/1FAIpQLSfTa1aVD0TPtuTtaR4Tfw3HowJcRjvcxdLHfauX-43YcEq4gw/viewform)

# The path to your CSV file containing the data for submissions
CSV_FILE_PATH=c:\\python-selenium-automations\\google\\form_data.csv
```

### 3. Prepare CSV File

Ensure your CSV file (`form_data.csv`) is formatted correctly with the following columns:

```csv
first_name,last_name,gender,age,profession,birth_date
John,Doe,Male,30,Software engineer,19930515
Jane,Smith,Female,28,Data Scientist,19950720
...
```

The data in the `form_data.csv` you provided is a good example of the required format.

## Usage

### Main Automation Script

To run the main Google Form automation script and process submissions from your CSV file:

```bash
python google/google.py
```

### Database Viewer

To view the current status of all submissions and get statistics:

```bash
python google/view.py
```

### Clear Database

To delete all data from the database and reset the auto-increment counter:

```bash
python google/clear_db.py
```

### Other Example Scripts

The `other` folder contains several standalone scripts to demonstrate different Selenium capabilities. These can be run independently.

* `Google.py`: A basic Google Form automation script.
* `Github.py`: Logs into GitHub and updates a `README.md` file with new content. **Note: You must update the `GITHUB_USERNAME`, `GITHUB_PASSWORD`, and `TWO_FACTOR_CODE` variables in the script before running it.**
* `Youtube.py`: Automates a search on YouTube and clicks the first video link.

## Troubleshooting

1.  **Environment Variables**: Double-check that your `.env` file is present in the `google` directory and that the `FORM_URL` and `CSV_FILE_PATH` are correct.
2.  **ChromeDriver**: Ensure you have the correct version of ChromeDriver installed that matches your Chrome browser version, and that it is in your system's PATH.
3.  **CSV Format**: Verify that your CSV file has the required columns and that the data is correctly formatted.
4.  **Logging**: Check the log files created by the `google.py` script for detailed error messages. The logs are stored in a `logs` subdirectory within the `google` folder.
