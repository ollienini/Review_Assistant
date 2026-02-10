import requests
import json

BASE_URL = "http://127.0.0.1:8001"

def log(msg):
    with open("verify_debug_history_output.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)

def test_debug_history():
    log("--- Testing Debug History Endpoint ---")
    
    # 1. Start Deep Mode (to populate history)
    log("1. Starting Deep Mode...")
    payload = {"text": "Debug History Test", "mode": "deep"}
    try:
        requests.post(f"{BASE_URL}/api/process", json=payload)
    except Exception as e:
        log(f"FAILED: Connection error {e}")
        return

    # 2. Get History
    log("\n2. Fetching History...")
    response = requests.get(f"{BASE_URL}/api/debug/history")
    if response.status_code != 200:
        log(f"FAILED: /api/debug/history returned {response.status_code}")
        return
    
    history = response.json()
    log(f"SUCCESS: Retrieved {len(history)} messages.")
    log(json.dumps(history, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    with open("verify_debug_history_output.txt", "w", encoding="utf-8") as f:
        f.write("")
    test_debug_history()
