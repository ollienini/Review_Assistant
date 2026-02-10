
import base64
import os

path = r"C:\Users\Oliver_Laptop\.gemini\antigravity\brain\7deb1246-dcb6-4b26-b5b2-b12b47a9c0b3\media__1770631931168.png"
out_path = "wifi_b64.txt"

try:
    if os.path.exists(path):
        with open(path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode('utf-8')
            with open(out_path, "w") as out:
                out.write(b64)
        print("DONE")
    else:
        print(f"FILE NOT FOUND: {path}")
except Exception as e:
    print(f"ERROR: {e}")
