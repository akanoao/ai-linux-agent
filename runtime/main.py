"""Main entry point for the AI agent server."""
import uvicorn
import sys
from pathlib import Path


def main():
    """Start the FastAPI server."""
    print("=" * 60)
    print("AI Linux Agent - Starting Server")
    print("=" * 60)
    print()
    print("Server will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print()
    print("Make sure Ollama is running with: ollama run qwen2.5:1.5b")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    try:
        uvicorn.run(
            "runtime.api:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        sys.exit(0)


if __name__ == "__main__":
    main()
