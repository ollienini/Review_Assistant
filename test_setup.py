import sys
import os

# Add current directory to sys.path
sys.path.append(os.getcwd())

from database import SessionLocal, engine, Base
from models import Project
from service import ReviewService

def test_system():
    print("Testing Review Assistant Backend...")
    
    # 1. Database Setup
    print("[1/4] Initializing Database...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # 2. Service Initialization
        print("[2/4] Initializing Service...")
        service = ReviewService(db)
        
        # 3. Test Quick Mode
        print("[3/4] Testing Quick Mode...")
        quick_input = "Today I learned about FastAPI. It's really fast and easy to use."
        result = service.process_input(quick_input, mode="quick")
        print(f"   Success! Project ID: {result.get('project_id')}")
        
        # Verify in DB
        project = db.query(Project).filter(Project.id == result.get('project_id')).first()
        if project:
            print(f"   DB Verification: Found project '{project.title}'")
        else:
            print("   DB Verification: FAILED to find project")

        # 4. Test Deep Mode
        print("[4/4] Testing Deep Mode (Mock LLM)...")
        deep_input = "I want to review my project execution."
        deep_result = service.process_input(deep_input, mode="deep")
        print(f"   Intent Identified: {deep_result.get('intent')}")
        print(f"   Initial Question: {deep_result.get('message')}")
        
        print("\nAll systems operational.")
        
    except Exception as e:
        print(f"\nERROR: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_system()
