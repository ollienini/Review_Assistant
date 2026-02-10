import sqlite3
import os

def verify_db_schema():
    print("\n--- Verifying DB Schema ---")
    try:
        conn = sqlite3.connect("review_assistant.db")
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(projects)")
        columns = [info[1] for info in cursor.fetchall()]
        conn.close()
        
        result_str = ""
        if "tags_methodology_details" in columns:
            result_str = "PASS: Column 'tags_methodology_details' exists in 'projects' table."
        else:
            result_str = "FAIL: Column 'tags_methodology_details' MISSING in 'projects' table."
            
        with open("verification_result.txt", "w") as f:
            f.write(result_str)
            
    except Exception as e:
        with open("verification_result.txt", "w") as f:
            f.write(f"ERROR: {str(e)}")

if __name__ == "__main__":
    verify_db_schema()
