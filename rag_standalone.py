#!/usr/bin/env python3
"""
Standalone RAG system with Ollama integration.
This is a simple, self-contained script for document-based Q&A.
"""

import argparse
import os
import json
from typing import List
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import requests


# Prompt template for RAG
PROMPT_TEMPLATE = """
Answer the user's question based only on the following context, give execution commands to run in bash.replace username with akanoao.:

Context:
{context}

Question:
{question}
"""


def load_docs(input_path: str) -> List[Document]:
    """Load documents from various file formats."""
    p = Path(input_path)
    if not p.exists():
        raise FileNotFoundError(f"{input_path} not found")

    docs: List[Document] = []
    if p.suffix.lower() == ".pdf":
        loader = PyPDFLoader(str(p))
        docs = loader.load()
    elif p.suffix.lower() in {".txt", ".md"}:
        loader = TextLoader(str(p), encoding="utf-8")
        docs = loader.load()
    elif p.suffix.lower() in {".jsonl", ".json"}:
        # Try to read JSONL of objects or JSON array of objects with 'text'/'content'
        items = []
        if p.suffix.lower() == ".jsonl":
            with open(p, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        else:
            items = json.loads(Path(p).read_text(encoding="utf-8"))

        for obj in items:
            text = obj.get("text") or obj.get("content") or obj.get("page_content") or ""
            if not text:
                # Fallback: join non-empty string fields
                text = " ".join([str(v) for v in obj.values() if isinstance(v, str)])
            docs.append(Document(page_content=text, metadata=obj if isinstance(obj, dict) else {}))
    else:
        raise ValueError("Unsupported file type. Use .pdf, .txt, .md, .jsonl, or .json")

    return docs


def build_vectorstore(docs: List[Document], model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """Build FAISS vector store from documents."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_documents(docs)
    embeddings = HuggingFaceEmbeddings(model_name=model_name)  # local, no API
    vs = FAISS.from_documents(chunks, embeddings)
    return vs, embeddings


def query_ollama(prompt: str, model: str = "qwen2.5:1.5b-instruct", base_url: str = "http://localhost:11434") -> str:
    """Query Ollama LLM with a prompt."""
    api_url = f"{base_url}/api/chat"
    
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False
    }
    
    try:
        response = requests.post(api_url, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result.get("message", {}).get("content", "Unable to generate answer.")
    except requests.exceptions.RequestException as e:
        return f"Error communicating with Ollama: {str(e)}"


def format_context(documents: List[Document]) -> str:
    """Format retrieved documents into context string."""
    context_parts = []
    for i, doc in enumerate(documents, 1):
        content = doc.page_content[:1200]  # Limit chunk size
        context_parts.append(f"[Document {i}]\n{content}")
    return "\n\n".join(context_parts)


def main():
    parser = argparse.ArgumentParser(description="Local RAG with Ollama integration.")
    parser.add_argument("input_path", help="Path to PDF/TXT/MD/JSONL/JSON")
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2",
                        help="HF embedding model name")
    parser.add_argument("--ollama-model", default="qwen2.5:1.5b-instruct",
                        help="Ollama model name")
    parser.add_argument("--ollama-url", default="http://localhost:11434",
                        help="Ollama API URL")
    parser.add_argument("--k", type=int, default=4, help="Top-k documents to retrieve")
    parser.add_argument("--no-llm", action="store_true", 
                        help="Use extractive mode (no LLM generation)")
    args = parser.parse_args()

    print(f"Loading: {args.input_path}")
    docs = load_docs(args.input_path)
    if not docs:
        print("No documents loaded. Exiting.")
        return

    print(f"Building vector store with model: {args.model}")
    vectorstore, embeddings = build_vectorstore(docs, model_name=args.model)
    retriever = vectorstore.as_retriever(search_kwargs={"k": args.k})

    # Check Ollama connection if using LLM
    if not args.no_llm:
        try:
            response = requests.get(f"{args.ollama_url}/api/tags", timeout=5)
            if response.status_code != 200:
                print(f"\nWarning: Cannot connect to Ollama at {args.ollama_url}")
                print("Falling back to extractive mode (no LLM generation)")
                print("To use LLM mode, start Ollama with: ollama run qwen2.5:1.5b-instruct")
                args.no_llm = True
            else:
                print(f"\nOllama connected successfully (model: {args.ollama_model})")
        except:
            print(f"\nWarning: Cannot connect to Ollama at {args.ollama_url}")
            print("Falling back to extractive mode")
            args.no_llm = True

    mode = "Extractive" if args.no_llm else "Generative (Ollama)"
    print(f"\nLocal RAG ready ({mode}). Type 'exit' to quit.")
    
    while True:
        q = input("\nYour question: ").strip()
        if q.lower() in {"exit", "quit"}:
            break

        # Retrieve relevant documents
        rel = retriever.get_relevant_documents(q)
        if not rel:
            print("No relevant chunks found. Try rephrasing.")
            continue

        # Format context
        context = format_context(rel)

        if args.no_llm:
            # Extractive mode: return concatenated chunks
            answer = context
        else:
            # Generative mode: use Ollama to generate answer
            prompt = PROMPT_TEMPLATE.format(context=context, question=q)
            answer = query_ollama(prompt, model=args.ollama_model, base_url=args.ollama_url)

        print("\n" + "=" * 80)
        print("ANSWER:")
        print("=" * 80)
        print(answer)
        print("=" * 80)

        print("\nSources:")
        for i, d in enumerate(rel, 1):
            src = d.metadata.get("source") or d.metadata.get("file_path") or "N/A"
            print(f"{i}. {src}")


if __name__ == "__main__":
    main()
