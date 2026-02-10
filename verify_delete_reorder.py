
import sqlite3
import os
import sys
from models import Project
from service import ReviewService
from database import SessionLocal, engine, Base

# Setup DB
Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    with open("verify_reorder_out.txt", "w") as f:
        try:
            setup_data()
            f.write("Setup Complete.\n")
            
            # Use a fresh session for verification to avoid stale data
            db_verify = SessionLocal()
            service = ReviewService(db_verify)
            f.write("Deleting Project 2...\n")
            result = service.delete_project_debug(2)
            f.write(f"Delete Result: {result}\n")
            
            # Check SQLite
            projects = db_verify.query(Project).order_by(Project.id).all()
            f.write("SQLite Projects after delete:\n")
            for p in projects:
                f.write(f"ID: {p.id}, Title: {p.title}\n")
                
            ids = [p.id for p in projects]
            if ids == [1, 2] and projects[1].title == "P3":
                f.write("PASS: SQLite reordered correctly (P3 became ID 2).\n")
            else:
                f.write(f"FAIL: SQLite reorder failed. IDs: {ids}\n")

            # Check Chroma
            from chroma_client import collection
            all_data = collection.get()
            f.write(f"Chroma IDs: {all_data['ids']}\n")
            
            # IDs in Chroma are strings
            if '1' in all_data['ids'] and '2' in all_data['ids'] and '3' not in all_data['ids']:
                # P2 ID should now hold P3's content (S3)
                p2_data = collection.get(ids=['2'])
                doc_content = p2_data['documents'][0]
                if doc_content == "S3":
                     f.write("PASS: Chroma reordered correctly (ID 2 is now S3).\n")
                else:
                     f.write(f"FAIL: Chroma ID 2 content is {doc_content}, expected S3\n")
            else:
                f.write("FAIL: Chroma IDs are not ['1', '2']\n")
                
        except Exception as e:
            f.write(f"Test Failed: {e}\n")
        finally:
            db_verify.close()
            
    print("Verification script finished. check verify_reorder_out.txt")

except Exception as e:
    with open("verify_reorder_out.txt", "w") as f:
        f.write(f"Script Crash: {e}")
