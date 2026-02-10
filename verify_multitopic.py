import sys
import os

# Ensure we can import service
sys.path.append(os.getcwd())

from service import ReviewService, GLOBAL_CONVERSATION_HISTORY, GLOBAL_TOPIC_INDICES
from database import SessionLocal
import service as service_mod

def test_multitopic_flow():
    print("--- Starting Multi-Topic Verification ---")
    db = SessionLocal()
    service = ReviewService(db)
    
    # 0. Clear any existing state
    service_mod.GLOBAL_CONVERSATION_HISTORY.clear()
    service_mod.GLOBAL_TOPIC_INDICES = [0]
    
    # 1. Start Topic A
    print("\n[Step 1] Initializing Topic A: 'Review my Python learning'")
    # Start Deep Mode
    res = service.process_input("复盘一下我学习Python的经历", "deep")
    print(f"Assistant: {res['message']}")
    print(f"DEBUG: Indices: {service_mod.GLOBAL_TOPIC_INDICES}")
    
    # 2. Turn in Topic A
    print("\n[Step 2] User: '我觉得函数式编程很难理解'")
    res = service.handle_stateful_turn("我觉得函数式编程很难理解")
    print(f"Assistant: {res['message']}")
    print(f"DEBUG: Indices: {service_mod.GLOBAL_TOPIC_INDICES}")
    
    # 3. Switch Topic B
    print("\n[Step 3] User Switch: '对了，完全不相关的话题，复盘一下上周末的徒步旅行'")
    # This should trigger topic switch
    res = service.handle_stateful_turn("对了，完全不相关的话题，复盘一下上周末的徒步旅行")
    print(f"Assistant (New Context): {res['message']}")
    
    # Check Indices (should have 2 items)
    print(f"DEBUG: Indices: {service_mod.GLOBAL_TOPIC_INDICES}")
    if len(service_mod.GLOBAL_TOPIC_INDICES) != 2:
        print("FAILURE: Topic indices did not update! Expected 2 topics.")
    else:
        print("SUCCESS: Topic indices updated correctly.")
        
    # 4. Turn in Topic B
    print("\n[Step 4] User: '风景很好，但是太累了'")
    res = service.handle_stateful_turn("风景很好，但是太累了")
    print(f"Assistant: {res['message']}")
    
    # 5. Summarize
    print("\n[Step 5] Summarizing Session")
    summary_res = service.summarize_session()
    
    if "summaries" in summary_res:
        print(f"SUCCESS: Generated {len(summary_res['summaries'])} summaries.")
        for i, s in enumerate(summary_res["summaries"]):
            print(f"  Summary {i+1} Title: {s.get('summary', 'No Summary')[:30]}...")
            print(f"  Project ID: {s.get('project_id')}")
    else:
        print("FAILURE: Response format incorrect or no summaries.")
        print(summary_res)

if __name__ == "__main__":
    test_multitopic_flow()
