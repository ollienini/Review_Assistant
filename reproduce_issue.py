import requests
import json

URL = "http://127.0.0.1:8000/api/process"

payload = {
    "text": "今天完成了一个很棒的项目复盘，学到了很多关于敏捷开发的知识。",
    "mode": "quick"
}

try:
    response = requests.post(URL, json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
