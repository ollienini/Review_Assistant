import sqlite3

def migrate():
    db_path = "review_assistant.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        cursor.execute("PRAGMA table_info(projects)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if "tags_methodology_details" not in columns:
            print("Adding 'tags_methodology_details' column to 'projects' table...")
            cursor.execute("ALTER TABLE projects ADD COLUMN tags_methodology_details TEXT")
            conn.commit()
            print("Migration successful.")
        else:
            print("Column 'tags_methodology_details' already exists. No migration needed.")
            
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
