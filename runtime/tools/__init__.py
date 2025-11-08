"""Tool registry and base classes."""
from typing import Dict, Callable, Any, List
from pydantic import BaseModel
import inspect


class ToolSchema(BaseModel):
    """Schema for a tool definition."""
    name: str
    description: str
    parameters: Dict[str, Any]


class ToolRegistry:
    """Registry for all available tools."""
    
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._schemas: Dict[str, ToolSchema] = {}
    
    def register(self, func: Callable, description: str):
        """Register a tool function with its schema."""
        name = func.__name__
        self._tools[name] = func
        
        # Extract Pydantic model from function signature
        sig = inspect.signature(func)
        params = {}
        
        for param_name, param in sig.parameters.items():
            if param_name == 'self':
                continue
            
            param_type = param.annotation
            if param_type == inspect.Parameter.empty:
                param_type = str
            
            # Convert Python types to JSON Schema types
            type_map = {
                str: "string",
                int: "integer",
                float: "number",
                bool: "boolean",
                list: "array",
                dict: "object"
            }
            
            json_type = type_map.get(param_type, "string")
            params[param_name] = {
                "type": json_type,
                "description": f"Parameter {param_name}"
            }
        
        schema = ToolSchema(
            name=name,
            description=description,
            parameters={
                "type": "object",
                "properties": params,
                "required": list(params.keys())
            }
        )
        
        self._schemas[name] = schema
    
    def get_tool(self, name: str) -> Callable:
        """Get a tool function by name."""
        return self._tools.get(name)
    
    def get_schema(self, name: str) -> ToolSchema:
        """Get a tool schema by name."""
        return self._schemas.get(name)
    
    def get_all_schemas(self) -> List[Dict[str, Any]]:
        """Get all tool schemas in OpenAI format."""
        schemas = []
        for schema in self._schemas.values():
            schemas.append({
                "type": "function",
                "function": {
                    "name": schema.name,
                    "description": schema.description,
                    "parameters": schema.parameters
                }
            })
        return schemas
    
    def list_tools(self) -> List[str]:
        """List all registered tool names."""
        return list(self._tools.keys())


# Global registry instance
registry = ToolRegistry()
