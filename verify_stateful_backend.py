import requests
import time
import sys

BASE_URL = "http://127.0.0.1:8001"

def log(msg):
    with open("verify_output.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)

def test_deep_mode_flow():
    log("--- Testing Deep Mode Flow ---")
    
    # 1. Start Deep Mode
    log("1. Starting Deep Mode...")
    payload = {
        "text": "我想复盘一下上周的 Review Assistant 后端开发",
        "mode": "deep"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/process", json=payload)
    except Exception as e:
        log(f"FAILED: Initial connection failed: {e}")
        return

    if response.status_code != 200:
        log(f"FAILED: /api/process returned {response.status_code}")
        log(response.text)
        return
    
    data = response.json()
    session_id = data.get("session_id")
    if not session_id:
        log("FAILED: No session_id returned")
        log(str(data))
        return
    log(f"SUCCESS: Session ID: {session_id}")
    log(f"Initial Message: {data.get('message')}")

    # 2. Chat Turn
    log("\n2. Sending Chat Message...")
    chat_payload = {
        "session_id": session_id,
        "content": "主要遇到的问题是环境配置比较麻烦。"
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=chat_payload)
    if response.status_code != 200:
        log(f"FAILED: /api/chat returned {response.status_code}")
        log(response.text)
        return
    
    chat_data = response.json()
    log(f"SUCCESS: Chat Response: {chat_data.get('message')}")

    # 3. Generate Summary
    log("\n3. Generating Summary...")
    summary_payload = {
        "session_id": session_id
    }
    response = requests.post(f"{BASE_URL}/api/summary", json=summary_payload)
    if response.status_code != 200:
        log(f"FAILED: /api/summary returned {response.status_code}")
        log(response.text)
        return
    
    summary_data = response.json()
    log("SUCCESS: Summary Generated")
    log(str(summary_data))

    # 4. Verify Cache Cleared
    log("\n4. Verifying Cache Cleared...")
    response = requests.post(f"{BASE_URL}/api/chat", json=chat_payload)
    if response.status_code == 400 or response.status_code == 500: # specific error for session not found
        log("SUCCESS: Session correctly invalidated.")
    else:
        log(f"WARNING: Session might still be active? Status: {response.status_code}")

if __name__ == "__main__":
    with open("verify_output.txt", "w", encoding="utf-8") as f:
        f.write("Starting Verification...\n")
    try:
        test_deep_mode_flow()
    except Exception as e:
        log(f"ERROR: {e}")
