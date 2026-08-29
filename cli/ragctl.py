#!/usr/bin/env python3
"""RAG CLI tool for document ingestion and querying."""

import argparse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from runtime.rag.loader import DocumentLoader
from runtime.rag.vectorstore import VectorStoreManager
from runtime.rag.retriever import RAGRetriever
from runtime.llm.client import LLMClient
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()


def cmd_ingest(args):
    """Ingest documents into a vector store."""
    console.print(f"\n[bold cyan]Loading documents from:[/bold cyan] {args.input}")
    
    try:
        # Load documents
        if Path(args.input).is_dir():
            docs = DocumentLoader.load_directory(args.input, recursive=args.recursive)
        else:
            docs = DocumentLoader.load(args.input)
        
        if not docs:
            console.print("[red]No documents loaded. Exiting.[/red]")
            return
        
        console.print(f"[green]✓[/green] Loaded {len(docs)} documents")
        
        # Create vector store
        vs_manager = VectorStoreManager(
            model_name=args.model,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap
        )
        
        vs_manager.create_vectorstore(docs)
        
        # Save vector store
        vs_manager.save(args.output)
        console.print(f"[green]✓[/green] Vector store saved to: {args.output}")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        sys.exit(1)


def cmd_query(args):
    """Query the RAG system."""
    console.print(f"\n[bold cyan]Loading vector store from:[/bold cyan] {args.vectorstore}")
    
    try:
        # Load vector store
        vs_manager = VectorStoreManager(model_name=args.model)
        vs_manager.load(args.vectorstore)
        
        # Initialize LLM client if using Ollama
        llm_client = None
        if args.use_llm:
            console.print(f"[cyan]Connecting to Ollama ({args.ollama_model})...[/cyan]")
            llm_client = LLMClient(
                base_url=args.ollama_url,
                model=args.ollama_model
            )
            
            if not llm_client.check_connection():
                console.print("[yellow]Warning: Cannot connect to Ollama. Using extractive mode.[/yellow]")
                llm_client = None
        
        # Create retriever
        retriever = RAGRetriever(
            vectorstore_manager=vs_manager,
            llm_client=llm_client,
            k=args.k
        )
        
        console.print("[green]✓[/green] RAG system ready\n")
        
        # Interactive or single query mode
        if args.query:
            # Single query mode
            _execute_query(retriever, args.query, args)
        else:
            # Interactive mode
            console.print("[bold]Interactive RAG Query Mode[/bold]")
            console.print("Type your question or 'exit' to quit\n")
            
            while True:
                try:
                    query = console.input("[bold cyan]Question:[/bold cyan] ").strip()
                    
                    if query.lower() in {"exit", "quit", "q"}:
                        console.print("\n[yellow]Goodbye![/yellow]")
                        break
                    
                    if not query:
                        continue
                    
                    _execute_query(retriever, query, args)
                    console.print()
                    
                except KeyboardInterrupt:
                    console.print("\n\n[yellow]Goodbye![/yellow]")
                    break
                except EOFError:
                    break
    
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        sys.exit(1)


def _execute_query(retriever, query, args):
    """Execute a single query."""
    console.print()
    
    if args.show_scores:
        # Debug mode with scores
        result = retriever.query_with_scores(query, k=args.k)
        
        table = Table(title="Retrieved Documents", show_header=True)
        table.add_column("Rank", style="cyan", width=6)
        table.add_column("Score", style="yellow", width=10)
        table.add_column("Content", style="white")
        
        for i, doc_result in enumerate(result["results"], 1):
            content = doc_result["content"][:200] + "..."
            score = f"{doc_result['score']:.4f}"
            table.add_row(str(i), score, content)
        
        console.print(table)
    else:
        # Normal query mode
        result = retriever.query(query, return_sources=args.show_sources, k=args.k)
        
        # Display answer
        answer_panel = Panel(
            result["answer"],
            title="[bold green]Answer[/bold green]",
            border_style="green"
        )
        console.print(answer_panel)
        
        # Display sources if requested
        if args.show_sources and "sources" in result:
            console.print("\n[bold]Sources:[/bold]")
            for i, source in enumerate(result["sources"], 1):
                console.print(f"\n[cyan]{i}.[/cyan] {source['content']}")
                if source.get("metadata"):
                    metadata = source["metadata"]
                    if "source" in metadata:
                        console.print(f"   [dim]Source: {metadata['source']}[/dim]")


def cmd_list(args):
    """List information about a vector store."""
    try:
        vs_manager = VectorStoreManager(model_name=args.model)
        vs_manager.load(args.vectorstore)
        
        vectorstore = vs_manager.get_vectorstore()
        
        if vectorstore:
            console.print(f"\n[bold]Vector Store Information[/bold]")
            console.print(f"Location: {args.vectorstore}")
            console.print(f"Model: {args.model}")
            console.print(f"Index size: {vectorstore.index.ntotal} vectors")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="RAG CLI - Document ingestion and querying with Ollama",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest documents into vector store")
    ingest_parser.add_argument("input", help="Path to file or directory")
    ingest_parser.add_argument("-o", "--output", default="./vectorstore",
                               help="Output directory for vector store (default: ./vectorstore)")
    ingest_parser.add_argument("-m", "--model", default=VectorStoreManager.DEFAULT_MODEL,
                               help="HuggingFace embedding model")
    ingest_parser.add_argument("--chunk-size", type=int, default=1000,
                               help="Text chunk size (default: 1000)")
    ingest_parser.add_argument("--chunk-overlap", type=int, default=150,
                               help="Chunk overlap (default: 150)")
    ingest_parser.add_argument("-r", "--recursive", action="store_true",
                               help="Recursively process directories")
    
    # Query command
    query_parser = subparsers.add_parser("query", help="Query the RAG system")
    query_parser.add_argument("-v", "--vectorstore", default="./vectorstore",
                              help="Path to vector store (default: ./vectorstore)")
    query_parser.add_argument("-q", "--query", help="Single query (interactive mode if not provided)")
    query_parser.add_argument("-k", type=int, default=4,
                              help="Number of documents to retrieve (default: 4)")
    query_parser.add_argument("-m", "--model", default=VectorStoreManager.DEFAULT_MODEL,
                              help="HuggingFace embedding model")
    query_parser.add_argument("--use-llm", action="store_true",
                              help="Use Ollama LLM for answer generation")
    query_parser.add_argument("--ollama-url", default="http://localhost:11434",
                              help="Ollama API URL (default: http://localhost:11434)")
    query_parser.add_argument("--ollama-model", default="qwen2.5:1.5b-instruct",
                              help="Ollama model name (default: qwen2.5:1.5b-instruct)")
    query_parser.add_argument("--show-sources", action="store_true",
                              help="Show source documents")
    query_parser.add_argument("--show-scores", action="store_true",
                              help="Show relevance scores (debug mode)")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List vector store information")
    list_parser.add_argument("-v", "--vectorstore", default="./vectorstore",
                             help="Path to vector store (default: ./vectorstore)")
    list_parser.add_argument("-m", "--model", default=VectorStoreManager.DEFAULT_MODEL,
                             help="HuggingFace embedding model")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == "ingest":
        cmd_ingest(args)
    elif args.command == "query":
        cmd_query(args)
    elif args.command == "list":
        cmd_list(args)


if __name__ == "__main__":
    main()
