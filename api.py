from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os
from pathlib import Path
from explainer import LegalDocumentExplainer
from pydantic import BaseModel
from typing import Optional
import logging

app = FastAPI(title="LegalEase API", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global explainer instance
explainer = None

# Request models
class QuestionRequest(BaseModel):
    question: str


@app.on_event("startup")
async def startup_event():
    """Initialize the LegalEase explainer on startup."""
    global explainer
    logging.basicConfig(level=logging.INFO)
    
    try:
        explainer = LegalDocumentExplainer()
        if explainer.initialize():
            logging.info("LegalEase API started successfully")
        else:
            logging.error("Failed to initialize Mistral 7B model")
    except Exception as e:
        logging.error(f"Startup error: {str(e)}")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "LegalEase API is running", "status": "healthy"}


@app.get("/status")
async def get_status():
    """Check the status of the LLM model."""
    if not explainer:
        return {"status": "error", "message": "Explainer not initialized"}
    
    model_ready = explainer.llm.check_ollama_status()
    return {
        "status": "ready" if model_ready else "not_ready",
        "model_ready": model_ready,
        "model_name": explainer.llm.model_name
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a legal document."""
    if not explainer:
        raise HTTPException(status_code=500, detail="Explainer not initialized")
    
    # Validate file type
    allowed_extensions = {'.pdf', '.docx', '.txt'}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file format. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Save uploaded file temporarily
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Process the document
        result = explainer.process_document(tmp_file_path)
        
        if not result:
            raise HTTPException(status_code=500, detail="Failed to process document")
        
        # Get document statistics
        stats = explainer.get_document_stats()
        result['stats'] = stats
        
        return JSONResponse(content=result)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
    
    finally:
        # Clean up temporary file
        try:
            os.unlink(tmp_file_path)
        except:
            pass


@app.post("/question")
async def ask_question(request: QuestionRequest):
    """Ask a question about the currently loaded document."""
    if not explainer:
        raise HTTPException(status_code=500, detail="Explainer not initialized")
    
    if not explainer.current_document:
        raise HTTPException(status_code=400, detail="No document loaded. Please upload a document first.")
    
    try:
        answer = explainer.answer_question(request.question)
        
        if not answer:
            return {"answer": "Sorry, I couldn't generate an answer to that question."}
        
        return {"answer": answer, "question": request.question}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")


@app.get("/document/stats")
async def get_document_stats():
    """Get statistics about the currently loaded document."""
    if not explainer:
        raise HTTPException(status_code=500, detail="Explainer not initialized")
    
    if not explainer.current_document:
        raise HTTPException(status_code=400, detail="No document loaded")
    
    stats = explainer.get_document_stats()
    return stats


@app.delete("/document")
async def clear_document():
    """Clear the currently loaded document from memory."""
    if not explainer:
        raise HTTPException(status_code=500, detail="Explainer not initialized")
    
    explainer.current_document = None
    explainer.current_sections = None
    
    return {"message": "Document cleared from memory"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
