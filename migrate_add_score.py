import sqlite3

def migrate():
    print("Startup: Checking database migration (Score & CheerUp)...")
    try:
        conn = sqlite3.connect("review_assistant.db")
        cursor = conn.cursor()
        
        # Get existing columns
        cursor.execute("PRAGMA table_info(projects)")
        columns = [info[1] for info in cursor.fetchall()]
        
        # Add score_logic if missing
        if "score_logic" not in columns:
            print("Migrating DB: Adding score_logic column...")
            cursor.execute("ALTER TABLE projects ADD COLUMN score_logic TEXT")
        
        # Add cheer_up_message if missing
        if "cheer_up_message" not in columns:
            print("Migrating DB: Adding cheer_up_message column...")
            cursor.execute("ALTER TABLE projects ADD COLUMN cheer_up_message TEXT")
            
        conn.commit()
        conn.close()
        print("Migration check successful.")
    except Exception as e:
        print(f"CRITICAL: Migration failed: {e}")

if __name__ == "__main__":
    migrate()
