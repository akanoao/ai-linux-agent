"""RAG retriever with Ollama integration."""

import logging
from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from .vectorstore import VectorStoreManager

# Setup logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class RAGRetriever:
    """Retrieval-Augmented Generation system."""
    
    PROMPT_TEMPLATE = """Answer the user's question based only on the following context:

Context:
{context}

Question:
{question}

Answer:"""
    
    def __init__(
        self,
        vectorstore_manager: VectorStoreManager,
        llm_client: Optional[Any] = None,
        k: int = 4
    ):
        """
        Initialize the RAG retriever.
        
        Args:
            vectorstore_manager: Vector store manager instance
            llm_client: Optional LLM client for generating answers
            k: Number of documents to retrieve
        """
        self.vectorstore_manager = vectorstore_manager
        self.llm_client = llm_client
        self.k = k
    
    def retrieve(self, query: str, k: Optional[int] = None) -> List[Document]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            k: Number of documents to retrieve (overrides default)
            
        Returns:
            List of relevant documents
        """
        k = k or self.k
        logger.debug(f"\n{'='*60}")
        logger.debug(f"RAG RETRIEVE CALLED")
        logger.debug(f"{'='*60}")
        logger.debug(f"Query: {query}")
        logger.debug(f"Number of docs to retrieve (k): {k}")
        
        docs = self.vectorstore_manager.similarity_search(query, k=k)
        
        logger.debug(f"\nRetrieved {len(docs)} documents:")
        for i, doc in enumerate(docs):
            logger.debug(f"\n--- Document {i+1} ---")
            logger.debug(f"Content length: {len(doc.page_content)} chars")
            logger.debug(f"Metadata: {doc.metadata}")
            logger.debug(f"Content preview: {doc.page_content[:150]}...")
        logger.debug(f"{'='*60}\n")
        
        return docs
    
    def retrieve_with_scores(
        self,
        query: str,
        k: Optional[int] = None
    ) -> List[tuple[Document, float]]:
        """
        Retrieve relevant documents with relevance scores.
        
        Args:
            query: Search query
            k: Number of documents to retrieve
            
        Returns:
            List of (document, score) tuples
        """
        k = k or self.k
        logger.debug(f"\n{'='*60}")
        logger.debug(f"RAG RETRIEVE WITH SCORES CALLED")
        logger.debug(f"{'='*60}")
        logger.debug(f"Query: {query}")
        logger.debug(f"Number of docs to retrieve (k): {k}")
        
        results = self.vectorstore_manager.similarity_search_with_score(query, k=k)
        
        logger.debug(f"\nRetrieved {len(results)} documents with scores:")
        for i, (doc, score) in enumerate(results):
            logger.debug(f"\n--- Document {i+1} ---")
            logger.debug(f"Relevance score: {score}")
            logger.debug(f"Content length: {len(doc.page_content)} chars")
            logger.debug(f"Metadata: {doc.metadata}")
            logger.debug(f"Content preview: {doc.page_content[:150]}...")
        logger.debug(f"{'='*60}\n")
        
        return results
    
    def format_context(self, documents: List[Document]) -> str:
        """
        Format retrieved documents into context string.
        
        Args:
            documents: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for i, doc in enumerate(documents, 1):
            content = doc.page_content[:1200]  # Limit chunk size
            context_parts.append(f"[Document {i}]\n{content}")
        
        return "\n\n".join(context_parts)
    
    def create_prompt(self, query: str, context: str) -> str:
        """
        Create a prompt with context and question.
        
        Args:
            query: User's question
            context: Retrieved context
            
        Returns:
            Formatted prompt
        """
        return self.PROMPT_TEMPLATE.format(
            context=context,
            question=query
        )
    
    def query(
        self,
        question: str,
        return_sources: bool = True,
        k: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Query the RAG system with a question.
        
        Args:
            question: User's question
            return_sources: Whether to return source documents
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with answer and optional sources
        """
        logger.debug(f"\n{'='*60}")
        logger.debug(f"RAG QUERY CALLED")
        logger.debug(f"{'='*60}")
        logger.debug(f"Question: {question}")
        logger.debug(f"Return sources: {return_sources}")
        logger.debug(f"k: {k}")
        
        # Retrieve relevant documents
        docs = self.retrieve(question, k=k)
        
        if not docs:
            logger.debug("No relevant documents found")
            logger.debug(f"{'='*60}\n")
            return {
                "answer": "No relevant information found in the knowledge base.",
                "sources": []
            }
        
        # Format context
        context = self.format_context(docs)
        logger.debug(f"\nFormatted context length: {len(context)} chars")
        logger.debug(f"Context preview: {context[:200]}...")
        
        # Generate answer if LLM client is available
        if self.llm_client:
            prompt = self.create_prompt(question, context)
            logger.debug(f"\nGenerated prompt length: {len(prompt)} chars")
            logger.debug(f"Prompt preview:\n{prompt[:300]}...")
            
            try:
                logger.debug("\nCalling LLM to generate answer...")
                response = self.llm_client.generate_response(
                    user_prompt=prompt,
                    tools=None
                )
                answer = response.get("content", "Unable to generate answer.")
                logger.debug(f"\nLLM generated answer length: {len(answer)} chars")
                logger.debug(f"Answer preview: {answer[:200]}...")
            except Exception as e:
                answer = f"Error generating answer: {str(e)}"
                logger.error(f"Error generating answer: {str(e)}", exc_info=True)
        else:
            # Fallback: return concatenated context
            logger.debug("\nNo LLM client available, returning context as answer")
            answer = context
        
        result = {"answer": answer}
        
        if return_sources:
            sources = []
            for doc in docs:
                source_info = {
                    "content": doc.page_content[:300] + "...",
                    "metadata": doc.metadata
                }
                sources.append(source_info)
            result["sources"] = sources
            logger.debug(f"\nIncluded {len(sources)} sources in result")
        
        logger.debug(f"{'='*60}\n")
        return result
    
    def query_with_scores(
        self,
        question: str,
        k: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Query with relevance scores for debugging.
        
        Args:
            question: User's question
            k: Number of documents to retrieve
            
        Returns:
            Dictionary with documents and scores
        """
        docs_with_scores = self.retrieve_with_scores(question, k=k)
        
        results = []
        for doc, score in docs_with_scores:
            results.append({
                "content": doc.page_content,
                "score": float(score),
                "metadata": doc.metadata
            })
        
        return {
            "query": question,
            "results": results
        }
