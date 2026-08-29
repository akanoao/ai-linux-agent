"""FastAPI server for the AI agent."""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import asyncio
import json
from pathlib import Path

from .llm.client import LLMClient
from .policy.guard import PolicyGuard
from .memory.db import Database
from .agent import Agent


# Request/Response models
class PromptRequest(BaseModel):
    prompt: str
    allow_sudo: bool = False
    use_rag: bool = True  # Enable RAG by default for better command understanding
    disable_file_tools: bool = False  # Enable file tools


class PromptResponse(BaseModel):
    success: bool
    response: str
    execution_log: List[Dict[str, Any]]
    iterations: int


class TaskHistoryItem(BaseModel):
    id: int
    prompt: str
    response: Optional[str]
    status: str
    created_at: str
    completed_at: Optional[str]


# Initialize FastAPI app
app = FastAPI(
    title="AI Linux Agent",
    description="Local AI agent for Linux system control",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
llm_client: Optional[LLMClient] = None
database: Optional[Database] = None
agent: Optional[Agent] = None


@app.on_event("startup")
async def startup_event():
    """Initialize components on startup."""
    global llm_client, database, agent
    
    # Initialize LLM client
    llm_client = LLMClient()
    
    # Initialize database
    database = Database()
    
    # Check LLM connection
    if not llm_client.check_connection():
        print("WARNING: Cannot connect to Ollama. Make sure it's running on http://localhost:11434")
    
    # Try to enable RAG if vectorstore exists
    from pathlib import Path
    default_vectorstore = Path("./vectorstore")
    if default_vectorstore.exists():
        try:
            llm_client.enable_rag(str(default_vectorstore))
            print(f"✓ RAG enabled with vectorstore: {default_vectorstore}")
        except Exception as e:
            print(f"WARNING: Could not enable RAG: {str(e)}")
    else:
        print(f"INFO: No vectorstore found at {default_vectorstore}. RAG disabled.")
        print("      To enable RAG, run: python cli/ragctl.py ingest <documents>")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    if database:
        database.close()


@app.get("/")
async def root():
    """Root endpoint - redirect to Web UI."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/webui/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    llm_status = llm_client.check_connection() if llm_client else False
    
    return {
        "status": "healthy" if llm_status else "degraded",
        "llm_connected": llm_status,
        "database_connected": database is not None
    }


@app.post("/prompt", response_model=PromptResponse)
async def process_prompt(request: PromptRequest):
    """
    Process a text prompt and execute the task.
    
    Args:
        request: Prompt request with text and sudo flag
        
    Returns:
        Task execution result
    """
    if not llm_client:
        raise HTTPException(status_code=503, detail="LLM client not initialized")
    
    if not database:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    # Create a temporary LLM client for this request if RAG setting differs
    request_llm_client = llm_client
    if not request.use_rag and llm_client.is_rag_enabled():
        # Create a new client without RAG for this request
        request_llm_client = LLMClient(
            base_url=llm_client.base_url,
            model=llm_client.model
        )
    
    # Create agent with policy guard
    policy_guard = PolicyGuard(allow_sudo=request.allow_sudo)
    agent = Agent(
        request_llm_client, 
        policy_guard, 
        database,
        disable_file_tools=request.disable_file_tools
    )
    
    # Process task with increased iterations
    result = agent.process_task(request.prompt, max_iterations=15)
    
    return PromptResponse(**result)


@app.post("/voice")
async def process_voice(
    audio: UploadFile = File(...),
    allow_sudo: bool = False
):
    """
    Process a voice input (STT -> prompt processing).
    
    Args:
        audio: Audio file upload
        allow_sudo: Whether to allow sudo operations
        
    Returns:
        Task execution result
    """
    try:
        from .speech.stt import transcribe_audio
        import tempfile
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            content = await audio.read()
            temp_file.write(content)
            temp_path = temp_file.name
        
        try:
            # Transcribe audio
            text = transcribe_audio(temp_path)
            
            if text.startswith("Error"):
                raise HTTPException(status_code=400, detail=text)
            
            # Process the transcribed text as a prompt
            policy_guard = PolicyGuard(allow_sudo=allow_sudo)
            agent = Agent(llm_client, policy_guard, database)
            result = agent.process_task(text)
            
            # Add transcribed text to response
            result["transcribed_text"] = text
            
            return result
        finally:
            # Clean up temp file
            import os
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    except ImportError:
        raise HTTPException(
            status_code=501,
            detail="Speech recognition not available. Install faster-whisper: pip install faster-whisper"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history", response_model=List[TaskHistoryItem])
async def get_history(limit: int = 10):
    """
    Get task history.
    
    Args:
        limit: Maximum number of tasks to return
        
    Returns:
        List of recent tasks
    """
    if not database:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    history = database.get_task_history(limit=limit)
    return history


@app.get("/task/{task_id}")
async def get_task_details(task_id: int):
    """
    Get detailed information about a specific task.
    
    Args:
        task_id: Task ID
        
    Returns:
        Task details with tool calls
    """
    if not database:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    task = database.get_task_details(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@app.get("/tools")
async def list_tools():
    """
    List all available tools.
    
    Returns:
        List of tool schemas
    """
    from .tools import registry
    
    return {
        "tools": registry.list_tools(),
        "count": len(registry.list_tools())
    }


@app.get("/models")
async def list_models():
    """
    List available LLM models.
    
    Returns:
        List of models
    """
    if not llm_client:
        raise HTTPException(status_code=503, detail="LLM client not initialized")
    
    models = llm_client.list_models()
    
    return {
        "models": models,
        "current": llm_client.model
    }


@app.get("/stream")
async def stream_events():
    """
    Server-Sent Events stream for real-time updates.
    
    Returns:
        SSE stream
    """
    async def event_generator():
        # Placeholder for SSE implementation
        yield f"data: {json.dumps({'type': 'connected', 'message': 'Stream connected'})}\n\n"
        
        # Keep connection alive
        while True:
            await asyncio.sleep(30)
            yield f"data: {json.dumps({'type': 'ping'})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


# Mount static files for Web UI (must be at the end, after all routes)
webui_path = Path(__file__).parent.parent / "webui"
if webui_path.exists():
    app.mount("/webui", StaticFiles(directory=str(webui_path)), name="webui")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
