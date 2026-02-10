import sys
import os

print("Starting check_imports.py", flush=True)
try:
    print("Importing sys, os...", flush=True)
    sys.path.append(os.getcwd())
    
    print("Importing sqlalchemy...", flush=True)
    import sqlalchemy
    print(f"Imported sqlalchemy {sqlalchemy.__version__}", flush=True)
    
    print("Importing database...", flush=True)
    from database import SessionLocal, engine, Base
    print("Imported database", flush=True)
    
    print("Importing models...", flush=True)
    from models import Project
    print("Imported models", flush=True)
    
    print("Importing service...", flush=True)
    from service import ReviewService
    print("Imported service", flush=True)
    
    print("Importing chromadb...", flush=True)
    import chromadb
    print(f"Imported chromadb {chromadb.__version__}", flush=True)
    
    print("All imports successful", flush=True)
except Exception as e:
    print(f"Import Error: {e}", flush=True)
