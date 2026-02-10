
import sys

try:
    import dashscope
    with open("dashscope_status.txt", "w") as f:
        f.write("Dashscope imported successfully\n")
        f.write(f"Location: {dashscope.__file__}\n")
except ImportError as e:
    with open("dashscope_status.txt", "w") as f:
        f.write(f"ImportError: {e}\n")
except Exception as e:
    with open("dashscope_status.txt", "w") as f:
        f.write(f"Error: {e}\n")
