import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Import our modules
from logic import BumblebeeLogic
from rag import RAGSystem
from vision import VisionSystem

load_dotenv()

# Global instances
rag_system = RAGSystem()
vision_system = VisionSystem()
bumblebee_logic = BumblebeeLogic(rag_system, vision_system)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load RAG system
    print("🐝 Bumblebee is waking up...")
    await rag_system.initialize()
    print("🐝 Bumblebee is ready to fly!")
    yield
    # Shutdown
    print("🐝 Bumblebee is going to sleep...")

app = FastAPI(title="Bumblebee AI Mentor", lifespan=lifespan)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all. Update for production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    session_id: str
    user_context: Optional[dict] = None

class ChatResponse(BaseModel):
    response: str
    step_image_url: Optional[str] = None
    voice_transcript: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Bumblebee AI Mentor Backend is Running 🐝"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response = await bumblebee_logic.process_message(
            request.message, 
            request.session_id,
            request.user_context
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-vision")
async def upload_vision(file: UploadFile = File(...), session_id: str = Form(...)):
    try:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        image_content = await file.read()
        analysis = await vision_system.analyze_image(image_content, session_id)
        
        # Integrate vision analysis into the chat flow
        response = await bumblebee_logic.process_vision_analysis(analysis, session_id)
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
