import requests
import sys

BASE_URL = "http://127.0.0.1:8001"

def log(msg):
    with open("verify_single_session_output.txt", "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)

def test_single_session_flow():
    log("--- Testing Single-Session Deep Mode Flow ---")
    
    # 1. Start Deep Mode (Resets Session)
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
    # Check NO session_id
    if "session_id" in data:
        log("WARNING: session_id returned (Should be removed, but non-critical)")
    
    log(f"SUCCESS: Deep Mode Started. Message: {data.get('message')}")

    # 2. Chat Turn (No ID)
    log("\n2. Sending Chat Message...")
    chat_payload = {
        "content": "主要遇到的问题是环境配置比较麻烦。"
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=chat_payload)
    if response.status_code != 200:
        log(f"FAILED: /api/chat returned {response.status_code}")
        log(response.text)
        return
    
    chat_data = response.json()
    log(f"SUCCESS: Chat Response: {chat_data.get('message')}")

    # 3. Generate Summary (No ID)
    log("\n3. Generating Summary...")
    summary_payload = {}
    response = requests.post(f"{BASE_URL}/api/summary", json=summary_payload)
    if response.status_code != 200:
        log(f"FAILED: /api/summary returned {response.status_code}")
        log(response.text)
        return
    
    summary_data = response.json()
    log("SUCCESS: Summary Generated")
    log(str(summary_data))

    # 4. Verify Session Cleared
    log("\n4. Verifying Session Cleared...")
    response = requests.post(f"{BASE_URL}/api/chat", json=chat_payload)
    if response.status_code == 200 and "error" in response.json().get("status", ""):
         log("SUCCESS: Session cleared (Application logic returned error as expected).")
    elif response.status_code == 500 or response.status_code == 400:
        log("SUCCESS: Session cleared (Http error).")
    else:
        log(f"WARNING: Session might still be active? Status: {response.status_code}")

if __name__ == "__main__":
    with open("verify_single_session_output.txt", "w", encoding="utf-8") as f:
        f.write("Starting Single Session Verification...\n")
    try:
        test_single_session_flow()
    except Exception as e:
        log(f"ERROR: {e}")
