
import sys
import traceback

with open("startup_error.txt", "w") as f:
    try:
        f.write("Attempting imports...\n")
        import sqlite3
        f.write("sqlite3 imported\n")
        import chromadb
        f.write("chromadb imported\n")
        from models import Project
        f.write("models imported\n")
        from service import ReviewService
        f.write("service imported\n")
        f.write("All imports successful.\n")
    except Exception:
        f.write("CRASH DURING IMPORT:\n")
        traceback.print_exc(file=f)
