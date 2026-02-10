
import subprocess
import sys

def install_package(package):
    print(f"Installing {package}...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package, "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"],
            capture_output=True,
            text=True,
            encoding='utf-8' # Explicitly set encoding for Windows
        )
        with open("install_log.txt", "w", encoding='utf-8') as f:
            f.write(f"Return Code: {result.returncode}\n")
            f.write("STDOUT:\n")
            f.write(result.stdout)
            f.write("\nSTDERR:\n")
            f.write(result.stderr)
        print("Installation complete. Check install_log.txt")
    except Exception as e:
        with open("install_log.txt", "w", encoding='utf-8') as f:
            f.write(f"Exception: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    install_package("dashscope")
