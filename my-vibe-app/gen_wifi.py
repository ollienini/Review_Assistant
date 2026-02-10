import base64
import os

file_path = "media__1770631931168.png"

if os.path.exists(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode('utf-8')
        print(f"B64:{b64}")
else:
    print("FILE_NOT_FOUND")
