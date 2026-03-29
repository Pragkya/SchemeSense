from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from database import engine, get_db
import models
import rag_service

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Scheme Eligibility Copilot API",
    description="RAG-powered backend for Indian government scheme discovery",
    version="1.0.0"
)

# Pydantic schema for request validation
class UserCreate(BaseModel):
    name: str
    profile_type: str # e.g. "Individual", "Student", "Farmer", "MSME"
    age: Optional[int] = None
    income: Optional[str] = None
    category: Optional[str] = None
    state: Optional[str] = None
    additional_details: Optional[str] = None

class ChatRequest(BaseModel):
    question: str

@app.post("/api/profile")
def create_profile(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a user's details to evaluate their eligibility.
    """
    db_user = models.User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "Profile created successfully", "user_id": db_user.id}

@app.post("/api/ingest")
def ingest_documents():
    """
    Trigger the digestion of PDFs from the knowledge_base folder into ChromaDB.
    """
    result = rag_service.ingest_pdfs()
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.get("/api/evaluate_schemes/{user_id}")
def evaluate_schemes(user_id: int, db: Session = Depends(get_db)):
    """
    Retrieve user profile and generate personalized scheme eligibility recommendations using RAG.
    """
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Convert User DB model to dict mapping
    user_dict = {
        "name": user.name,
        "profile_type": user.profile_type,
        "age": user.age,
        "income": user.income,
        "category": user.category,
        "state": user.state,
        "additional_details": user.additional_details
    }
    
    # Run RAG scheme matching algorithm
    try:
        recommendation_text = rag_service.evaluate_user_eligibility(user_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    return {
        "user_id": user_id,
        "recommendations": recommendation_text
    }

@app.post("/api/chat")
def chat(request: ChatRequest):
    """
    Follow up queries after looking at recommended schemes.
    """
    try:
        answer = rag_service.chat_about_scheme(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"question": request.question, "answer": answer}
