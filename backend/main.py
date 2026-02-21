import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import asyncio

# Import our modules (use package-relative imports)
from .logic import BumblebeeLogic
from .rag import RAGSystem
from .vision import VisionSystem
from .image_gen import ImageGenerator

load_dotenv()

# Global instances
rag_system = RAGSystem()
vision_system = VisionSystem()
image_generator = ImageGenerator()
bumblebee_logic = BumblebeeLogic(rag_system, vision_system, image_generator)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load RAG system in background
    print("🐝 Bumblebee is waking up...")
    try:
        # Initialize RAG without blocking server startup (5-second timeout)
        try:
            await asyncio.wait_for(rag_system.initialize(), timeout=5.0)
        except asyncio.TimeoutError:
            print("⚠️  RAG initialization timed out (server still running)")
        print("🐝 Bumblebee is ready to fly!")
    except Exception as e:
        print(f"❌ Bumblebee startup warning: {e}")
    yield
    # Shutdown
    print("🐝 Bumblebee is going to sleep...")

app = FastAPI(title="Bumblebee AI Mentor", lifespan=lifespan)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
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
    is_milestone: bool = False

class ImageGenRequest(BaseModel):
    step_description: str

@app.get("/")
async def root():
    return {"message": "Bumblebee AI Mentor Backend is Running 🐝"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response = await asyncio.wait_for(
            bumblebee_logic.process_message(
                request.message, 
                request.session_id,
                request.user_context
            ),
            timeout=35.0  # Total timeout for chat endpoint (must exceed inner LLM timeout)
        )
        return response
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Request timed out. Please try again.")
    except Exception as e:
        print(f"Chat Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-vision", response_model=ChatResponse)
async def upload_vision(file: UploadFile = File(...), session_id: str = Form(...)):
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        image_content = await file.read()
        
        # Vision analysis with timeout
        analysis = await asyncio.wait_for(
            vision_system.analyze_image(image_content, session_id),
            timeout=15.0
        )
        
        # Integrate vision analysis into the chat flow
        response = await asyncio.wait_for(
            bumblebee_logic.process_vision_analysis(analysis, session_id),
            timeout=15.0
        )
        
        return response
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Vision processing timed out.")
    except Exception as e:
        print(f"Vision Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-step-image")
async def generate_step_image_endpoint(request: ImageGenRequest):
    try:
        url = await image_generator.generate_step_image(request.step_description)
        if not url:
            return {"image_url": None, "error": "Image generation failed or disabled"}
        return {"image_url": url}
    except Exception as e:
        print(f"Image Gen Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

