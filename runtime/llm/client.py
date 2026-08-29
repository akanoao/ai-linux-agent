"""LLM client for Ollama integration."""
import requests
import json
import logging
from typing import List, Dict, Any, Optional
from .prompts import get_system_prompt
from pathlib import Path

# Setup logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class LLMClient:
    """Client for interacting with Ollama LLM."""
    
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5:1.5b-instruct",
        rag_vectorstore_path: Optional[str] = None
    ):
        self.base_url = base_url
        self.model = model
        self.api_url = f"{base_url}/api/chat"
        
        # RAG components (lazy loaded)
        self.rag_vectorstore_path = rag_vectorstore_path
        self._rag_retriever = None
    
    def chat(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Send a chat request to Ollama with optional tool calling.
        
        Args:
            messages: List of message dictionaries with role and content
            tools: Optional list of tool schemas in OpenAI format
            temperature: Sampling temperature
            
        Returns:
            Response dictionary with message and optional tool_calls
        """
        # Debug: Log incoming messages
        logger.debug("=" * 80)
        logger.debug("LLM CHAT REQUEST")
        logger.debug("=" * 80)
        logger.debug(f"Model: {self.model}")
        logger.debug(f"Temperature: {temperature}")
        logger.debug(f"Number of messages: {len(messages)}")
        logger.debug(f"Tools provided: {len(tools) if tools else 0}")
        
        # Log each message in detail
        for i, msg in enumerate(messages):
            logger.debug(f"\n--- Message {i+1} ({msg.get('role', 'unknown')}) ---")
            content = msg.get('content', '')
            if len(content) > 500:
                logger.debug(f"{content[:500]}... (truncated, total: {len(content)} chars)")
            else:
                logger.debug(content)
        
        # Log tools being sent
        if tools:
            logger.debug(f"\n--- Tools ({len(tools)}) ---")
            for tool in tools[:5]:  # Log first 5 tools
                logger.debug(f"  - {tool.get('function', {}).get('name', 'unknown')}: {tool.get('function', {}).get('description', '')[:100]}")
            if len(tools) > 5:
                logger.debug(f"  ... and {len(tools) - 5} more tools")
        
        # Prepare the request payload
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        
        # Add tools if provided
        if tools:
            payload["tools"] = tools
        
        try:
            logger.debug(f"\nSending request to Ollama API: {self.api_url}")
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            message = result.get("message", {})
            
            # Debug: Log LLM response
            logger.debug("\n" + "=" * 80)
            logger.debug("LLM RESPONSE")
            logger.debug("=" * 80)
            logger.debug(f"Role: {message.get('role', 'unknown')}")
            
            # Log content
            content = message.get('content', '')
            if content:
                logger.debug(f"\n--- Content ---")
                if len(content) > 500:
                    logger.debug(f"{content[:500]}... (truncated, total: {len(content)} chars)")
                else:
                    logger.debug(content)
            
            # Log tool calls
            tool_calls = message.get('tool_calls', [])
            if tool_calls:
                logger.debug(f"\n--- Tool Calls ({len(tool_calls)}) ---")
                for i, tc in enumerate(tool_calls):
                    function = tc.get('function', {})
                    logger.debug(f"\nTool Call {i+1}:")
                    logger.debug(f"  ID: {tc.get('id', 'N/A')}")
                    logger.debug(f"  Function: {function.get('name', 'unknown')}")
                    logger.debug(f"  Arguments: {function.get('arguments', '{}')}")
            else:
                logger.debug("\n--- No Tool Calls ---")
            
            logger.debug("=" * 80 + "\n")
            
            return message
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error communicating with LLM: {str(e)}")
            return {
                "role": "assistant",
                "content": f"Error communicating with LLM: {str(e)}"
            }
    
    def generate_response(
        self,
        user_prompt: str,
        tools: Optional[List[Dict[str, Any]]] = None,
        conversation_history: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a response for a user prompt.
        
        Args:
            user_prompt: The user's input text
            tools: Optional list of available tools
            conversation_history: Optional previous messages
            
        Returns:
            LLM response with content and/or tool_calls
        """
        logger.debug("\n" + "=" * 80)
        logger.debug("GENERATE_RESPONSE CALLED")
        logger.debug("=" * 80)
        logger.debug(f"User prompt: {user_prompt[:200] if user_prompt else 'None'}")
        logger.debug(f"Tools: {len(tools) if tools else 0}")
        logger.debug(f"Conversation history: {len(conversation_history) if conversation_history else 0} messages")
        
        messages = []
        
        # Get base system prompt
        system_prompt = get_system_prompt()
        logger.debug(f"\nBase system prompt length: {len(system_prompt)} chars")
        
        # If RAG is enabled, add relevant context to system prompt
        if self.is_rag_enabled():
            logger.debug("\n*** RAG IS ENABLED ***")
            try:
                # Initialize RAG if not already done
                if self._rag_retriever is None:
                    logger.debug("Initializing RAG retriever...")
                    self._init_rag()
                    logger.debug("RAG retriever initialized successfully")
                
                # Retrieve relevant documents
                logger.debug(f"\nRetrieving documents for query: '{user_prompt[:100]}...'")
                docs = self._rag_retriever.retrieve(user_prompt, k=3)
                
                logger.debug(f"Retrieved {len(docs)} documents from RAG")
                
                if docs:
                    logger.debug("\n--- RAG DOCUMENTS RETRIEVED ---")
                    for i, doc in enumerate(docs):
                        logger.debug(f"\nDocument {i+1}:")
                        logger.debug(f"  Content length: {len(doc.page_content)} chars")
                        logger.debug(f"  Metadata: {doc.metadata}")
                        logger.debug(f"  Preview: {doc.page_content[:200]}...")
                    
                    context = "\n\n".join([doc.page_content for doc in docs])
                    logger.debug(f"\nTotal RAG context length: {len(context)} chars")
                    
                    rag_addition = f"\n\nRELEVANT CONTEXT FROM KNOWLEDGE BASE:\n{context}\n\nUSE THIS CONTEXT TO HELP EXECUTE THE COMMAND, BUT STILL CALL TOOLS TO EXECUTE!"
                    system_prompt += rag_addition
                    
                    logger.debug(f"Enhanced system prompt with RAG context (new length: {len(system_prompt)} chars)")
                else:
                    logger.debug("No documents retrieved from RAG")
                    
            except Exception as e:
                # If RAG fails, continue without it
                logger.error(f"RAG retrieval failed: {str(e)}", exc_info=True)
        else:
            logger.debug("\n*** RAG IS DISABLED ***")
        
        # Add system prompt with RAG context if available
        messages.append({
            "role": "system",
            "content": system_prompt
        })
        
        # Add conversation history if provided
        if conversation_history:
            logger.debug(f"\nAdding {len(conversation_history)} messages from conversation history")
            messages.extend(conversation_history)
        
        # Add user prompt
        if user_prompt:
            messages.append({
                "role": "user",
                "content": user_prompt
            })
        
        logger.debug(f"\nTotal messages to send: {len(messages)}")
        logger.debug("=" * 80 + "\n")
        
        return self.chat(messages, tools=tools)
    
    def check_connection(self) -> bool:
        """Check if Ollama is running and accessible."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def list_models(self) -> List[str]:
        """List available models in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            data = response.json()
            return [model["name"] for model in data.get("models", [])]
        except:
            return []
    
    def _init_rag(self):
        """Initialize RAG components (lazy loading)."""
        if self._rag_retriever is not None:
            return
        
        if not self.rag_vectorstore_path:
            raise ValueError("RAG vectorstore path not configured")
        
        try:
            from ..rag.vectorstore import VectorStoreManager
            from ..rag.retriever import RAGRetriever
            
            # Load vector store
            vs_manager = VectorStoreManager()
            vs_manager.load(self.rag_vectorstore_path)
            
            # Create retriever
            self._rag_retriever = RAGRetriever(
                vectorstore_manager=vs_manager,
                llm_client=self,
                k=4
            )
        except Exception as e:
            raise RuntimeError(f"Failed to initialize RAG: {str(e)}")
    
    def enable_rag(self, vectorstore_path: str):
        """
        Enable RAG with a specific vector store.
        
        Args:
            vectorstore_path: Path to the vector store directory
        """
        self.rag_vectorstore_path = vectorstore_path
        self._rag_retriever = None  # Reset to force reload
        self._init_rag()
    
    def disable_rag(self):
        """Disable RAG functionality."""
        self.rag_vectorstore_path = None
        self._rag_retriever = None
    
    def is_rag_enabled(self) -> bool:
        """Check if RAG is enabled."""
        return self.rag_vectorstore_path is not None
    
    def query_with_rag(
        self,
        question: str,
        k: int = 4,
        return_sources: bool = False
    ) -> Dict[str, Any]:
        """
        Query using RAG (Retrieval-Augmented Generation).
        
        Args:
            question: User's question
            k: Number of documents to retrieve
            return_sources: Whether to return source documents
            
        Returns:
            Dictionary with answer and optional sources
        """
        self._init_rag()
        return self._rag_retriever.query(
            question=question,
            return_sources=return_sources,
            k=k
        )
    
    def generate_response_with_rag(
        self,
        user_prompt: str,
        k: int = 4
    ) -> Dict[str, Any]:
        """
        Generate a response using RAG if enabled, otherwise use standard generation.
        
        Args:
            user_prompt: The user's input text
            k: Number of documents to retrieve (if RAG is enabled)
            
        Returns:
            LLM response with content
        """
        if self.is_rag_enabled():
            try:
                result = self.query_with_rag(user_prompt, k=k, return_sources=False)
                return {
                    "role": "assistant",
                    "content": result.get("answer", "Unable to generate answer.")
                }
            except Exception as e:
                # Fallback to standard generation on error
                return self.generate_response(user_prompt)
        else:
            return self.generate_response(user_prompt)
