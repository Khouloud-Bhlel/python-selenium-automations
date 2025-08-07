import sqlite3
import os


def clear_database(db_path: str = "form_submissions.db") -> bool:
    if not os.path.exists(db_path):
        print(f"❌ Database file '{db_path}' not found!")
        return False
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Get count before deletion
            cursor.execute('SELECT COUNT(*) FROM submissions')
            count_before = cursor.fetchone()[0]
            
            # Clear all data
            cursor.execute('DELETE FROM submissions')
            
            # Reset auto-increment counter
            cursor.execute('DELETE FROM sqlite_sequence WHERE name="submissions"')
            
            conn.commit()
            
            print(f"✅ Successfully deleted {count_before} entries from database")
            print("✅ Database is now empty and auto-increment counter reset")
            return True
            
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def verify_empty_database(db_path: str = "form_submissions.db") -> bool:
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM submissions')
            count = cursor.fetchone()[0]
            print(f"📊 Current database count: {count}")
            return True
    except Exception as e:
        print(f"❌ Error verifying: {e}")
        return False


def get_user_confirmation() -> bool:
    confirm = input("Are you sure you want to delete ALL data from the database? (yes/no): ")
    return confirm.lower() in ['yes', 'y']


def main() -> None:
    print("🗄️ Database Clear Utility")
    print("=" * 40)
    
    if get_user_confirmation():
        if clear_database():
            print("\n🔍 Verifying database is empty...")
            verify_empty_database()
        else:
            print("❌ Failed to clear database")
    else:
        print("❌ Operation cancelled")


if __name__ == "__main__":
    main()
