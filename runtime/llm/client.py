"""LLM client for Ollama integration."""
import requests
import json
from typing import List, Dict, Any, Optional
from .prompts import get_system_prompt


class LLMClient:
    """Client for interacting with Ollama LLM."""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:1.5b-instruct"):
        self.base_url = base_url
        self.model = model
        self.api_url = f"{base_url}/api/chat"
    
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
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            return result.get("message", {})
            
        except requests.exceptions.RequestException as e:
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
        messages = []
        
        # Add system prompt with current context
        messages.append({
            "role": "system",
            "content": get_system_prompt()
        })
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add user prompt
        messages.append({
            "role": "user",
            "content": user_prompt
        })
        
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
