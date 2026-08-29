"""Vector store management for RAG."""

import os
from pathlib import Path
from typing import List, Optional
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


class VectorStoreManager:
    """Manage vector stores for document retrieval."""
    
    DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    DEFAULT_CHUNK_SIZE = 1000
    DEFAULT_CHUNK_OVERLAP = 150
    
    def __init__(
        self,
        model_name: str = DEFAULT_MODEL,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP
    ):
        """
        Initialize the vector store manager.
        
        Args:
            model_name: HuggingFace embedding model name
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
        """
        self.model_name = model_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize embeddings (local, no API required)
        print(f"Loading embedding model: {model_name}")
        self.embeddings = HuggingFaceEmbeddings(model_name=model_name)
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        self.vectorstore: Optional[FAISS] = None
    
    def create_vectorstore(self, documents: List[Document]) -> FAISS:
        """
        Create a vector store from documents.
        
        Args:
            documents: List of documents to index
            
        Returns:
            FAISS vector store
        """
        if not documents:
            raise ValueError("No documents provided")
        
        print(f"Splitting {len(documents)} documents into chunks...")
        chunks = self.text_splitter.split_documents(documents)
        print(f"Created {len(chunks)} chunks")
        
        print("Building vector store...")
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        print("Vector store created successfully")
        
        return self.vectorstore
    
    def add_documents(self, documents: List[Document]) -> None:
        """
        Add documents to an existing vector store.
        
        Args:
            documents: List of documents to add
        """
        if not self.vectorstore:
            raise ValueError("No vector store exists. Create one first.")
        
        chunks = self.text_splitter.split_documents(documents)
        self.vectorstore.add_documents(chunks)
        print(f"Added {len(chunks)} chunks to vector store")
    
    def save(self, save_path: str) -> None:
        """
        Save the vector store to disk.
        
        Args:
            save_path: Directory path to save the vector store
        """
        if not self.vectorstore:
            raise ValueError("No vector store to save")
        
        path = Path(save_path)
        path.mkdir(parents=True, exist_ok=True)
        
        self.vectorstore.save_local(str(path))
        print(f"Vector store saved to {save_path}")
    
    def load(self, load_path: str) -> FAISS:
        """
        Load a vector store from disk.
        
        Args:
            load_path: Directory path containing the vector store
            
        Returns:
            Loaded FAISS vector store
        """
        path = Path(load_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Vector store not found at {load_path}")
        
        print(f"Loading vector store from {load_path}...")
        self.vectorstore = FAISS.load_local(
            str(path),
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        print("Vector store loaded successfully")
        
        return self.vectorstore
    
    def get_vectorstore(self) -> Optional[FAISS]:
        """Get the current vector store."""
        return self.vectorstore
    
    def similarity_search(
        self,
        query: str,
        k: int = 4
    ) -> List[Document]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            k: Number of documents to return
            
        Returns:
            List of relevant documents
        """
        if not self.vectorstore:
            raise ValueError("No vector store available")
        
        return self.vectorstore.similarity_search(query, k=k)
    
    def similarity_search_with_score(
        self,
        query: str,
        k: int = 4
    ) -> List[tuple[Document, float]]:
        """
        Search for similar documents with relevance scores.
        
        Args:
            query: Search query
            k: Number of documents to return
            
        Returns:
            List of (document, score) tuples
        """
        if not self.vectorstore:
            raise ValueError("No vector store available")
        
        return self.vectorstore.similarity_search_with_score(query, k=k)
