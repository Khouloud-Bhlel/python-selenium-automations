# Google Form Automation with Database

This script automates the submission of Google Forms using data from a CSV file, with complete database tracking, retry logic, and comprehensive error handling.

## Features

- **Database Storage**: All data, statuses, timestamps, and retry counts are stored in SQLite database
- **Retry Logic**: Automatic retry up to 3 attempts for failed submissions
- **CSV Integration**: Load data from CSV file (path configurable via environment variable)
- **Comprehensive Logging**: Track submission status, error messages, and retry attempts
- **Resume Capability**: Can resume processing from where it left off
- **Statistics**: Detailed statistics and monitoring capabilities

## Setup

1. **Install Dependencies**
   ```bash
   pip install selenium python-dotenv
   ```

2. **Configure Environment Variables**
   Create a `.env` file in the project root:
   ```
   FORM_URL=https://docs.google.com/forms/d/e/your-form-id/viewform
   CSV_FILE_PATH=c:\python-selenium-automations\form_data.csv
   ```

3. **Prepare CSV File**
   Ensure your CSV file has the following columns:
   ```csv
   first_name,last_name,gender,age,profession,birth_date
   John,Doe,Male,30,Software engineer,19930515
   Jane,Smith,Female,28,Data Scientist,19950720
   ...
   ```

## File Structure

```
python-selenium-automations/
├── database_helper.py      # Database operations class
├── google/
│   └── Google-step2.py    # Main automation script
├── monitor.py             # Database monitoring script
├── .env                   # Environment variables
├── .env.example          # Environment variables template
├── sample_form_data.csv  # Sample CSV with 15 entries
└── form_submissions.db   # SQLite database (created automatically)
```

## Usage

### Run Form Automation
```bash
cd c:\python-selenium-automations\google
python Google-step2.py
```

### Monitor Progress
```bash
# Show statistics
python monitor.py stats

# Show all entries
python monitor.py all

# Show pending entries (failed or not yet processed)
python monitor.py pending

# Clear all data (use with caution)
python monitor.py clear
```

## Database Schema

The `submissions` table contains:
- `id`: Primary key
- `first_name`, `last_name`, `gender`, `age`, `profession`, `birth_date`: Form data
- `status`: 'pending', 'success', or 'error'
- `submission_date`: Timestamp when successfully submitted
- `error_message`: Error details if failed
- `retry_count`: Number of attempts made
- `created_at`, `updated_at`: Record timestamps

## Retry Logic

- Maximum 3 attempts per entry
- If an entry fails, it will be retried on subsequent runs
- After 3 failed attempts, the entry status remains 'error'
- You can monitor failed entries using `python monitor.py pending`

## Success Detection

The script looks for these success messages:
1. Arabic: "لقد تم تسجيل ردك."
2. English: "Your response has been recorded"

## Error Handling

- Page-specific errors (Page 1, Page 2)
- Success message detection failures
- Unexpected selenium errors
- All errors are logged with timestamps and retry counts

## Resume Capability

The script automatically:
- Skips entries that have already been successfully submitted
- Retries entries that failed but haven't reached the maximum retry limit
- Shows statistics of previous runs

## Example Output

```
Found 15 entries to process
Found 10 pending entries to process

--- Processing John Doe ---
Previous attempts: 0
Attempt 1/3 for John Doe
Opening form for John Doe...
✓ Form submitted successfully!
✓ Successfully processed John Doe

--- Final Summary ---
Processed in this run: 10
Successful in this run: 8
Failed in this run: 2

--- Overall Statistics ---
Total entries: 15
Total successful: 13
Total failed: 2
Still pending: 0
Overall success rate: 86.7%
```

## Troubleshooting

1. **Environment Variables**: Ensure `.env` file exists with correct FORM_URL and CSV_FILE_PATH
2. **ChromeDriver**: Make sure ChromeDriver is installed and in PATH
3. **CSV Format**: Verify CSV has required columns with correct headers
4. **Form Elements**: Update XPath selectors if form structure changes
5. **Database Issues**: Check file permissions for database creation/access
