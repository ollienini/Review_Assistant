from fastapi import FastAPI, Depends, HTTPException, Body, Request, WebSocket, WebSocketDisconnect
import asyncio
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from database import engine, Base, get_db
from models import UserInput, ProjectResponse, ChatMessage, ChatRequest, SummaryRequest, ProjectUpdate
from service import ReviewService
from utils import FixBadJsonMiddleware, normalize_text
import uvicorn

# Create Database Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Review Assistant API", description="Backend for Review Assistant App")
app.add_middleware(FixBadJsonMiddleware)

@app.on_event("startup")
def startup_event():
    # Run legacy migration
    import sqlite3
    print("Startup: Checking database migration...")
    try:
        conn = sqlite3.connect("review_assistant.db")
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(projects)")
        columns = [info[1] for info in cursor.fetchall()]
        if "tags_methodology_details" not in columns:
            print("Migrating DB: Adding tags_methodology_details column...")
            cursor.execute("ALTER TABLE projects ADD COLUMN tags_methodology_details TEXT")
            conn.commit()
        conn.close()
    except Exception as e:
        print(f"CRITICAL: Migration failed: {e}")
        
    # Run new migration for score/cheer
    from migrate_add_score import migrate as migrate_score
    migrate_score()

@app.get("/")
def read_root():
    return {"message": "欢迎使用复盘助手 API"}

@app.post("/api/process", response_model=Dict[str, Any])
def process_input(user_input: UserInput, db: Session = Depends(get_db)):
    """
    Process initial input (text or voice) and route to appropriate mode.
    Middleware handles unescaped control characters in JSON.
    """
    try:
        # Clean text
        text = normalize_text(user_input.text)
        
        service = ReviewService(db)
        result = service.process_input(text, user_input.mode)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat", response_model=Dict[str, Any])
def chat_turn(request: ChatRequest = Body(...), db: Session = Depends(get_db)):
    """
    Handle a turn in the Deep Mode conversation using GLOBAL session.
    """
    try:
        # Clean content
        content = normalize_text(request.content)
        
        service = ReviewService(db)
        # Stateful conversation (Global)
        result = service.handle_stateful_turn(content)
        return result
    except ValueError as ve:
         raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/summary", response_model=Dict[str, Any])
def generate_summary(request: SummaryRequest = Body(...), db: Session = Depends(get_db)):
    """
    Finalize the deep mode conversation, generate summary/SOP, and clear the GLOBAL session.
    """
    service = ReviewService(db)
    try:
        result = service.summarize_session()
        return result
    except ValueError as ve:
         raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/debug/history", response_model=List[Dict[str, str]])
def get_debug_history(db: Session = Depends(get_db)):
    """
    Get the current global conversation history (Debug only).
    """
    service = ReviewService(db)
    return service.get_current_history()

# Verification / Debug Endpoints
from models import Project

@app.get("/api/projects", response_model=List[ProjectResponse])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    projects = db.query(Project).order_by(Project.id.desc()).offset(skip).limit(limit).all()
    return projects

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.put("/api/projects/{project_id}", response_model=Dict[str, Any])
def update_project(project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)):
    """
    Update a project's title, summary and cheer_up_message.
    """
    service = ReviewService(db)
    result = service.update_project(project_id, project_update.title, project_update.summary, project_update.cheer_up_message)
    if result["status"] == "error":
        raise HTTPException(status_code=404, detail=result["message"])
    return result

@app.delete("/api/clear_all", response_model=Dict[str, str])
def clear_all_data(db: Session = Depends(get_db)):
    """
    Clear all data from database (SQLite & ChromaDB).
    """
    service = ReviewService(db)
    result = service.clear_all_data()
    return result

@app.delete("/api/debug/projects/{project_id}", response_model=Dict[str, Any])
def delete_project_debug(project_id: int, db: Session = Depends(get_db)):
    """
    Debug: Delete a project and reorder subsequent IDs.
    """
    service = ReviewService(db)
    result = service.delete_project_debug(project_id)
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    return result

# --- Voice / STT Endpoints ---
from voice_service import VoiceRecorder

# Global recorder instance
# Note: This limits the server to one recording session at a time (Singleton pattern effectively)
recorder = VoiceRecorder()

@app.post("/api/voice/start")
def start_voice_recording():
    """
    Start the server-side microphone recording.
    """
    return recorder.start_recording()

@app.post("/api/voice/stop")
def stop_voice_recording():
    """
    Stop recording and return the transcribed text.
    """
    return recorder.stop_recording()

@app.websocket("/api/voice/stream")
async def websocket_voice_stream(websocket: WebSocket):
    await websocket.accept()
    # In older python/fastapi versions, get_running_loop might not work if called outside async context contextually, 
    # but here we are in an async def, so it is fine.
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    async def send_text(text):
        await websocket.send_text(text)

    def stream_callback(text):
        try:
            # Schedule the coroutine in the event loop
            asyncio.run_coroutine_threadsafe(send_text(text), loop)
        except Exception as e:
            print(f"Error sending to websocket: {e}", flush=True)

    try:
        # Start recording with callback
        # Note: We assume only one client at a time for the singleton recorder
        result = recorder.start_recording(stream_callback=stream_callback)
        if result["status"] == "error":
            await websocket.send_text(f"ERROR: {result['message']}")
            await websocket.close()
            return

        # Listen for messages (expecting 'stop')
        while True:
            data = await websocket.receive_text()
            if data == "stop":
                break
    except WebSocketDisconnect:
        print("WebSocket disconnected", flush=True)
    except Exception as e:
        print(f"WebSocket error: {e}", flush=True)
    finally:
        # ensuring recording stops
        stop_result = recorder.stop_recording()
        try:
            await websocket.send_text("END")
            await websocket.close()
        except:
            pass

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
