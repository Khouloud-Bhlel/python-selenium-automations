import sqlite3
import os
from db_helper import DatabaseHelper


class DatabaseViewer:
    
    def __init__(self, db_path: str = "form_submissions.db"):
        self.db_path = db_path
        self.table_width = 140
        # Initialize database helper to ensure tables exist
        self.db_helper = DatabaseHelper(db_path)
        
    def _all_data(self) -> None:
        print("🗄️  Google Form Submissions Database")
        print("=" * 60)
        
        if not os.path.exists(self.db_path):
            print(f"❌ Database file '{self.db_path}' not found!")
            return
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM submissions ORDER BY id')
                rows = cursor.fetchall()
        except sqlite3.Error as e:
            print(f"❌ Database error: {e}")
            return
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return
        
        if not rows:
            print("📝 No data found in database")
            return
        
        print(f"\n✅ Found {len(rows)} entries in database:")
        print("=" * self.table_width)
        
        self._print_header()
        
        for row in rows:
            self._print_row(row)
        
        print("=" * self.table_width)
        self._print_statistics(len(rows))

    def _print_header(self):
        print(f"{'ID':<4} {'Name':<25} {'Gender':<8} {'Age':<4} {'Profession':<20} {'Birth Date':<12} {'Status':<10} {'Date':<20}")
        print("-" * self.table_width)

    def _print_row(self, row):
        full_name = f"{row['first_name']} {row['last_name']}"
        profession = row['profession'][:18] + ".." if len(row['profession']) > 20 else row['profession']
        submission_date = row['submission_date'] or "N/A"
        
        print(f"{row['id']:<4} {full_name:<25} {row['gender']:<8} {row['age']:<4} {profession:<20} {row['birth_date']:<12} {row['status']:<10} {submission_date:<20}")

    def _print_statistics(self, total):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'success'")
                success_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'error'")
                error_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM submissions WHERE status = 'pending'")
                pending_count = cursor.fetchone()[0]
                
                success_rate = (success_count / total * 100) if total > 0 else 0
                
                print(f"\n📊 Statistics:")
                print(f"   Total: {total}")
                print(f"   Success: {success_count} ({success_rate:.1f}%)")
                print(f"   Errors: {error_count}")
                print(f"   Pending: {pending_count}")
                
        except Exception as e:
            print(f"❌ Error calculating statistics: {e}")


def main() -> None:
    viewer = DatabaseViewer()
    viewer._all_data()


if __name__ == "__main__":
    main()
