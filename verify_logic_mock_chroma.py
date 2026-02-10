import sys
import os
from unittest.mock import MagicMock

# Mock chroma_client BEFORE importing service
sys.modules["chroma_client"] = MagicMock()
sys.modules["chroma_client"].add_project_vector = MagicMock()
sys.modules["chroma_client"].query_similar_projects = MagicMock(return_value={'documents': []})
sys.modules["chroma_client"].clear_collection = MagicMock()

# Also mock openai to avoid API calls and costs during logic verification
# We will mock the return values to simulate the flow
sys.modules["openai"] = MagicMock()
mock_client = MagicMock()
sys.modules["openai"].OpenAI = MagicMock(return_value=mock_client)

# Define mock responses for the LLM
def mock_llm_create(*args, **kwargs):
    messages = kwargs.get("messages", [])
    last_msg = messages[-1]["content"] if messages else ""
    
    mock_response = MagicMock()
    
    # Logic for responses
    if "分析用户的意图" in last_msg:
        content = "Review" if "复盘" in last_msg else "NewProject"
    elif "JSON" in last_msg:
        # It's demanding JSON response (Deep Mode / Summary)
        if "generate summary" in last_msg.lower() or "生成总结" in last_msg:
             content = '{"message": "Proceeding with summary", "CoT": "Thinking about summary..."}'
        elif "Task: Determine if" in last_msg:
            # Topic Check
            if "完全不相关" in last_msg:
                content = "YES"
            else:
                content = "NO"
        elif "System Context" in last_msg: # Fallback for topic check prompt
             content = "NO"
        elif "Summarize ALL topics" in last_msg or "基于完整的复盘" in last_msg:
             content = '{"title": "Topic Summary", "summary": "This is a summary of the topic.", "project_type": "Test", "domain": "Test", "methodology": "Test", "methodology_details": "Test Details"}'
        else:
            # Normal conversational turn
            content = '{"message": "This is a mock response from AI.", "CoT": "Mocking reasoning."}'
    else:
        content = "Mock response"
        
    mock_response.choices = [MagicMock(message=MagicMock(content=content))]
    return mock_response

mock_client.chat.completions.create.side_effect = mock_llm_create

# Setup execution path
sys.path.append(os.getcwd())

# Now import service
from service import ReviewService, GLOBAL_CONVERSATION_HISTORY, GLOBAL_TOPIC_INDICES
from database import SessionLocal
import service as service_mod

def test_logic_flow():
    print("--- Starting Logic Verification (Mocked) ---")
    db = SessionLocal()
    service = ReviewService(db)
    
    # 0. Clear State
    service_mod.GLOBAL_CONVERSATION_HISTORY.clear()
    service_mod.GLOBAL_TOPIC_INDICES = [0]
    
    # 1. Start Topic A
    print("\n[Step 1] Start Topic A")
    res = service.process_input("复盘 A", "deep")
    print(f"Result: {res['message']}")
    
    # 2. Topic A Turn
    print("\n[Step 2] Turn Topic A")
    res = service.handle_stateful_turn("Continue Topic A")
    print(f"Result: {res['message']}")
    assert len(service_mod.GLOBAL_TOPIC_INDICES) == 1, "Should still be 1 topic"
    
    # 3. Switch Topic
    print("\n[Step 3] Switch Topic B (Input contains '完全不相关')")
    res = service.handle_stateful_turn("完全不相关 Topic B")
    print(f"Result: {res['message']}")
    assert len(service_mod.GLOBAL_TOPIC_INDICES) == 2, f"Should be 2 topics, got {len(service_mod.GLOBAL_TOPIC_INDICES)}"
    
    # 4. Finalize
    print("\n[Step 4] Summarize")
    res = service.summarize_session()
    print(f"Summary Result Keys: {res.keys()}")
    
    with open("verification_result.txt", "w") as f:
        if res.get("status") == "success" and len(res.get("summaries", [])) == 2:
            print("SUCCESS: Logic Verified with Mocking.")
            f.write("SUCCESS")
        else:
            print("FAILURE: Logic Verification Failed.")
            print(res)
            f.write(f"FAILURE: {res}")

if __name__ == "__main__":
    try:
        test_logic_flow()
    except Exception as e:
        with open("verification_result.txt", "w") as f:
            f.write(f"CRITICAL FAILURE: {e}")
        print(e)
