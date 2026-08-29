"""Document loader for various file formats."""

import json
from pathlib import Path
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader


class DocumentLoader:
    """Load documents from various file formats."""
    
    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".json", ".jsonl"}
    
    @staticmethod
    def load(input_path: str) -> List[Document]:
        """
        Load documents from a file.
        
        Args:
            input_path: Path to the file to load
            
        Returns:
            List of Document objects
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file type is not supported
        """
        path = Path(input_path)
        
        if not path.exists():
            raise FileNotFoundError(f"{input_path} not found")
        
        suffix = path.suffix.lower()
        
        if suffix not in DocumentLoader.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: {suffix}. "
                f"Supported types: {', '.join(DocumentLoader.SUPPORTED_EXTENSIONS)}"
            )
        
        if suffix == ".pdf":
            return DocumentLoader._load_pdf(path)
        elif suffix in {".txt", ".md"}:
            return DocumentLoader._load_text(path)
        elif suffix in {".json", ".jsonl"}:
            return DocumentLoader._load_json(path)
        
        return []
    
    @staticmethod
    def _load_pdf(path: Path) -> List[Document]:
        """Load PDF documents."""
        loader = PyPDFLoader(str(path))
        return loader.load()
    
    @staticmethod
    def _load_text(path: Path) -> List[Document]:
        """Load text documents."""
        loader = TextLoader(str(path), encoding="utf-8")
        return loader.load()
    
    @staticmethod
    def _load_json(path: Path) -> List[Document]:
        """Load JSON/JSONL documents."""
        items = []
        
        if path.suffix.lower() == ".jsonl":
            # Load JSONL (one JSON object per line)
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        else:
            # Load JSON array
            content = path.read_text(encoding="utf-8")
            data = json.loads(content)
            if isinstance(data, list):
                items = data
            else:
                items = [data]
        
        # Convert items to Documents
        docs = []
        for obj in items:
            if not isinstance(obj, dict):
                continue
            
            # Try to extract text content
            text = (
                obj.get("text") or 
                obj.get("content") or 
                obj.get("page_content") or 
                ""
            )
            
            if not text:
                # Fallback: join non-empty string fields
                text = " ".join([
                    str(v) for v in obj.values() 
                    if isinstance(v, str) and v.strip()
                ])
            
            if text:
                docs.append(Document(
                    page_content=text,
                    metadata=obj
                ))
        
        return docs
    
    @staticmethod
    def load_directory(directory_path: str, recursive: bool = False) -> List[Document]:
        """
        Load all supported documents from a directory.
        
        Args:
            directory_path: Path to the directory
            recursive: Whether to search subdirectories
            
        Returns:
            List of all loaded documents
        """
        path = Path(directory_path)
        
        if not path.is_dir():
            raise ValueError(f"{directory_path} is not a directory")
        
        docs = []
        pattern = "**/*" if recursive else "*"
        
        for file_path in path.glob(pattern):
            if file_path.is_file() and file_path.suffix.lower() in DocumentLoader.SUPPORTED_EXTENSIONS:
                try:
                    file_docs = DocumentLoader.load(str(file_path))
                    docs.extend(file_docs)
                    print(f"Loaded {len(file_docs)} documents from {file_path.name}")
                except Exception as e:
                    print(f"Error loading {file_path.name}: {e}")
        
        return docs
