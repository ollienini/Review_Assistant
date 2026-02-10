import sqlite3
import os

DB_PATH = "review_assistant.db"

def check_schema():
    print(f"Checking schema for {DB_PATH}...")
    if not os.path.exists(DB_PATH):
        print("Database file not found!")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("PRAGMA table_info(projects)")
        columns = cursor.fetchall()
        print("Columns in 'projects' table:")
        found = False
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
            if col[1] == "tags_methodology_details":
                found = True
        
        if found:
            print("SUCCESS: 'tags_methodology_details' column found.")
        else:
            print("FAILURE: 'tags_methodology_details' column NOT found.")
            
    except Exception as e:
        print(f"Error checking schema: {e}")
    finally:
        conn.close()

def test_insert():
    print("\nTesting manual insertion...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO projects (title, summary, tags_methodology_details)
            VALUES (?, ?, ?)
        """, ("Test Project", "Summary", "Details"))
        conn.commit()
        print("SUCCESS: Manual insertion worked.")
        # Cleanup
        cursor.execute("DELETE FROM projects WHERE title = 'Test Project'")
        conn.commit()
    except Exception as e:
        print(f"FAILURE: Manual insertion failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_schema()
    test_insert()
