from sqlalchemy import Column, Integer, String, DateTime, Text, LargeBinary
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# SQLAlchemy Models
class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    summary = Column(Text)
    tags_project_type = Column(String, index=True)
    tags_domain = Column(String, index=True)
    tags_methodology = Column(String, index=True)
    tags_methodology_details = Column(Text)
    score_logic = Column(Text, nullable=True) # Stores JSON string
    cheer_up_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    # vectors: blob (optional storage, primary is ChromaDB)
    vectors = Column(LargeBinary, nullable=True)

# Pydantic Schemas
class ProjectBase(BaseModel):
    title: str
    summary: str
    tags_project_type: Optional[str] = None
    tags_domain: Optional[str] = None
    tags_methodology: Optional[str] = None
    tags_methodology_details: Optional[str] = None
    score_logic: Optional[str] = None
    cheer_up_message: Optional[str] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    cheer_up_message: Optional[str] = None

class UserInput(BaseModel):
    text: str
    mode: str  # "quick" or "deep"
    voice_file: Optional[str] = None # Placeholder for file path if voice is uploaded

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    content: str

class SummaryRequest(BaseModel):
    pass
