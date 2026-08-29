"""Main entry point for the AI agent server."""
import uvicorn
import sys
import logging
from pathlib import Path


def setup_logging():
    """Configure detailed logging for debugging."""
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # Setup console handler for INFO and above
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Setup file handler for DEBUG and above
    log_file = Path(__file__).parent.parent / "debug.log"
    file_handler = logging.FileHandler(log_file, mode='w')  # Overwrite each run
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Configure specific loggers
    logging.getLogger('runtime.llm.client').setLevel(logging.DEBUG)
    logging.getLogger('runtime.rag.retriever').setLevel(logging.DEBUG)
    logging.getLogger('runtime.agent').setLevel(logging.DEBUG)
    
    # Reduce noise from other libraries
    logging.getLogger('uvicorn').setLevel(logging.WARNING)
    logging.getLogger('uvicorn.access').setLevel(logging.WARNING)
    logging.getLogger('httpx').setLevel(logging.WARNING)
    
    print(f"Debug logging enabled. Log file: {log_file}")
    return log_file


def main():
    """Start the FastAPI server."""
    print("=" * 60)
    print("AI Linux Agent - Starting Server")
    print("=" * 60)
    print()
    
    # Setup logging
    log_file = setup_logging()
    
    print("Server will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print()
    print("Make sure Ollama is running with: ollama run qwen2.5:1.5b")
    print()
    print(f"Debug logs: {log_file}")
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
            log_level="warning"  # Reduce uvicorn noise in console
        )
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        sys.exit(0)


if __name__ == "__main__":
    main()
