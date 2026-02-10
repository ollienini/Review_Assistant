import requests
import json
import sqlite3

BASE_URL = "http://localhost:8000"

def verify_db_schema():
    print("\n--- Verifying DB Schema ---")
    conn = sqlite3.connect("review_assistant.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(projects)")
    columns = [info[1] for info in cursor.fetchall()]
    conn.close()
    
    if "tags_methodology_details" in columns:
        print("PASS: Column 'tags_methodology_details' exists in 'projects' table.")
    else:
        print("FAIL: Column 'tags_methodology_details' MISSING in 'projects' table.")

def verify_api_structure():
    print("\n--- Verifying API Structure (Models) ---")
    # This checks if the code update was effective by checking if we can instantiate the model,
    # but practically we need to check the running API.
    # Since we can't easily restart the server from here without killing the user process (if running),
    # we will just check the file content or assume the user restarts.
    # However, if we can run a quick mock test, that's better.
    
    # We will try to create a dummy project directly in DB and read it back via API if server is running.
    # If server is not running, we'll skip API test.
    
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("Server is running. Attempting to verify API response structure...")
            # We can't easily inject a project via API without LLM call in this setup easily?
            # actually we can just check /api/projects
            response = requests.get(f"{BASE_URL}/api/projects")
            if response.status_code == 200:
                projects = response.json()
                if projects:
                    first_project = projects[0]
                    if "tags_methodology_details" in first_project:
                        print("PASS: API response contains 'tags_methodology_details' field.")
                    else:
                        print(f"FAIL: 'tags_methodology_details' missing in API response. Got keys: {first_project.keys()}")
                else:
                    print("WARN: No projects found to verify API response structure.")
            else:
                 print(f"FAIL: Could not fetch projects. Status: {response.status_code}")
        else:
             print("Server not reachable.")
    except Exception as e:
        print(f"Server check failed (expected if server not running): {e}")

if __name__ == "__main__":
    verify_db_schema()
    verify_api_structure()
