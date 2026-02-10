import sys
import os

# Add current directory to sys.path
sys.path.append(os.getcwd())

from database import SessionLocal, engine, Base
from service import ReviewService, conversation_cache

def log(msg):
    print(msg)

def test_stateful_logic():
    log("--- Testing Stateful Logic (In-Process) ---")
    
    # Setup DB
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    service = ReviewService(db)

    try:
        # 1. Start Deep Mode
        log("1. Starting Deep Mode...")
        initial_text = "I want to review my backend development."
        result = service.process_input(initial_text, mode="deep")
        
        session_id = result.get("session_id")
        if not session_id:
            log("FAILED: No session_id returned")
            return
        
        log(f"SUCCESS: Session ID: {session_id}")
        # Verify cache has entry
        if session_id in conversation_cache:
            log(f"SUCCESS: Cache entry found. Length: {len(conversation_cache[session_id])}")
        else:
            log("FAILED: Cache entry NOT found")
            return

        # 2. Chat Turn
        log("\n2. Sending Chat Message...")
        user_msg = "The main issue was testing."
        chat_result = service.handle_stateful_turn(session_id, user_msg)
        log(f"SUCCESS: Chat Response: {chat_result.get('message')}")
        
        # Verify cache updated (User + Assistant = +2 messages)
        # Initial was 2 (System + User) + 1 (Assistant) = 3? No, let's check service logic.
        # _start_deep_mode: messages = [System, User]. Call LLM. Append Assistant. Cache = 3 messages.
        # handle_stateful_turn: Append User. Call LLM. Append Assistant. Cache = 3 + 2 = 5 messages.
        expected_len = 5
        current_len = len(conversation_cache[session_id])
        if current_len >= expected_len:
             log(f"SUCCESS: Find {current_len} messages in cache (Expected >= {expected_len})")
        else:
             log(f"WARNING: Cache length {current_len} seems low.")

        # 3. Generate Summary
        log("\n3. Generating Summary...")
        summary_result = service.summarize_session(session_id)
        log("SUCCESS: Summary Generated")
        # log(str(summary_result))

        # 4. Verify Cache Cleared
        log("\n4. Verifying Cache Cleared...")
        if session_id not in conversation_cache:
            log("SUCCESS: Session correctly invalidated (removed from cache).")
        else:
            log("FAILED: Session still in cache!")

    except Exception as e:
        log(f"ERROR: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_stateful_logic()
