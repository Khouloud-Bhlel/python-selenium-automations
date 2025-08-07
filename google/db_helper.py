import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseHelper:
    """Helper class for SQLite database operations"""
    
    def __init__(self, db_path: str = "form_submissions.db"):

        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables if they don't exist"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if table exists first
                cursor.execute('''
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='submissions'
                ''')
                table_exists = cursor.fetchone() is not None
                
                if not table_exists:
                    # Create submissions table
                    cursor.execute('''
                        CREATE TABLE submissions (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            first_name TEXT NOT NULL,
                            last_name TEXT NOT NULL,
                            gender TEXT NOT NULL,
                            age INTEGER NOT NULL,
                            profession TEXT NOT NULL,
                            birth_date TEXT NOT NULL,
                            status TEXT NOT NULL DEFAULT 'pending',
                            submission_date TEXT,
                            error_message TEXT,
                            retry_count INTEGER DEFAULT 0,
                            created_at TEXT NOT NULL,
                            updated_at TEXT NOT NULL
                        )
                    ''')
                    conn.commit()
                    print("✅ Database table created successfully")
                else:
                    print("✅ Database table already exists")
                
        except sqlite3.Error as e:
            print(f"❌ Error initializing database: {e}")
            raise
    
    def insert_entry(self, row_data: Dict) -> int:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                cursor.execute('''
                    INSERT INTO submissions 
                    (first_name, last_name, gender, age, profession, birth_date, 
                     status, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    row_data['first_name'],
                    row_data['last_name'],
                    row_data['gender'],
                    row_data['age'],
                    row_data['profession'],
                    row_data['birth_date'],
                    'pending',
                    current_time,
                    current_time
                ))
                
                record_id = cursor.lastrowid
                conn.commit()
                print(f"Entry inserted with ID: {record_id}")
                return record_id
                
        except sqlite3.Error as e:
            print(f"Error inserting entry: {e}")
            raise
    
    def update_submission_status(self, record_id: int, status: str, 
                               error_message: str = "", retry_count: int = 0):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                submission_date = current_time if status == 'success' else None
                
                cursor.execute('''
                    UPDATE submissions 
                    SET status = ?, submission_date = ?, error_message = ?, 
                        retry_count = ?, updated_at = ?
                    WHERE id = ?
                ''', (status, submission_date, error_message, retry_count, 
                      current_time, record_id))
                
                conn.commit()
                print(f"Record {record_id} updated with status: {status}")
                
        except sqlite3.Error as e:
            print(f"Error updating submission status: {e}")
            raise
    
    def get_entry_by_id(self, record_id: int) -> Optional[Dict]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute('SELECT * FROM submissions WHERE id = ?', (record_id,))
                row = cursor.fetchone()
                
                if row:
                    return dict(row)
                return None
                
        except sqlite3.Error as e:
            print(f"Error retrieving entry: {e}")
            raise
    
    def get_all_entries(self) -> List[Dict]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute('SELECT * FROM submissions ORDER BY id')
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
                
        except sqlite3.Error as e:
            print(f"Error retrieving all entries: {e}")
            raise
    
    def get_pending_entries(self) -> List[Dict]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM submissions 
                    WHERE status IN ('pending', 'error') AND retry_count < 3
                    ORDER BY id
                ''')
                rows = cursor.fetchall()
                
                return [dict(row) for row in rows]
                
        except sqlite3.Error as e:
            print(f"Error retrieving pending entries: {e}")
            raise
    
    def delete_entry(self, record_id: int):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('DELETE FROM submissions WHERE id = ?', (record_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    print(f"Record {record_id} deleted successfully")
                else:
                    print(f"No record found with ID: {record_id}")
                
        except sqlite3.Error as e:
            print(f"Error deleting entry: {e}")
            raise
    
    def get_statistics(self) -> Dict:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get total count
                cursor.execute('SELECT COUNT(*) FROM submissions')
                total = cursor.fetchone()[0]
                
                # Get success count
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'success'")
                success = cursor.fetchone()[0]
                
                # Get error count
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'error'")
                error = cursor.fetchone()[0]
                
                # Get pending count
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'pending'")
                pending = cursor.fetchone()[0]
                
                return {
                    'total': total,
                    'success': success,
                    'error': error,
                    'pending': pending,
                    'success_rate': (success / total * 100) if total > 0 else 0
                }
                
        except sqlite3.Error as e:
            print(f"Error getting statistics: {e}")
            raise
    
    def clear_all_data(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM submissions')
                conn.commit()
                print("All data cleared from database")
                
        except sqlite3.Error as e:
            print(f"Error clearing data: {e}")
            raise
