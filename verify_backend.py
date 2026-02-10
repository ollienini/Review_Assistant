import sys
import os
import json

# Add current directory to sys.path
sys.path.append(os.getcwd())

from database import SessionLocal, engine, Base
from models import Project
from service import ReviewService

def verify_backend():
    print("=== Verifying Review Assistant Backend ===")
    
    # 1. Database Setup
    print("\n[Step 1] Initializing Database...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        service = ReviewService(db)
        
        # 2. Test Quick Mode
        print("\n[Step 2] Testing Quick Mode...")
        quick_text = "I completed the backend refactoring. It was challenging to integrate the new API but I learned a lot about Pydantic."
        result = service.process_input(quick_text, mode="quick")
        print(f"   Status: {result.get('status')}")
        print(f"   Project ID: {result.get('project_id')}")
        print(f"   Summary: {result.get('summary')}")
        
        if result.get('status') != "success":
            print("   FAILED: Quick Mode did not return success.")
            return

        # 3. Test Deep Mode (Start)
        print("\n[Step 3] Testing Deep Mode (Start)...")
        deep_text = "I want to review the backend refactoring project."
        deep_start = service.process_input(deep_text, mode="deep")
        
        print(f"   Mode: {deep_start.get('mode')}")
        print(f"   Intent: {deep_start.get('intent')}")
        print(f"   Context Used: {deep_start.get('context_used')}")
        print(f"   System Message Present: {'system_message' in deep_start}")
        print(f"   Assistant Message: {deep_start.get('message')}")

        if 'system_message' not in deep_start:
            print("   FAILED: System Message not returned.")
            return

        # 4. Test Multi-turn
        print("\n[Step 4] Testing Deep Mode (Turn 2)...")
        # Client constructs history including system message
        history = [
            {"role": "system", "content": deep_start['system_message']},
            {"role": "user", "content": deep_text},
            {"role": "assistant", "content": deep_start['message']},
            {"role": "user", "content": "The main challenge was handling the state in a stateless API."}
        ]
        
        turn_result = service.handle_conversation_turn(history)
        print(f"   Status: {turn_result.get('status')}")
        print(f"   Assistant Message: {turn_result.get('message')}")

        # 5. Finalize
        print("\n[Step 5] Finalizing Deep Mode...")
        history.append({"role": "assistant", "content": turn_result['message']})
        history.append({"role": "user", "content": "Please generate summary."})
        
        final_result = service.handle_conversation_turn(history)
        print(f"   Status: {final_result.get('status')}")
        print(f"   Project ID: {final_result.get('project_id')}")
        print(f"   Result Data: {json.dumps(final_result.get('result', {}), indent=2)}")

        if final_result.get('status') == "completed":
            print("\n=== Verification SUCCESS ===")
        else:
            print("\n=== Verification FAILED to complete ===")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    verify_backend()
