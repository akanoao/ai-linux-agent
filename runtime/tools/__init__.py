"""Tool registry and base classes."""
from typing import Dict, Callable, Any, List, Optional, Tuple
from pydantic import BaseModel
import inspect


class ToolSchema(BaseModel):
    """Schema for a tool definition."""
    name: str
    description: str
    parameters: Dict[str, Any]
    examples: Optional[List[Dict[str, Any]]] = None


class ToolRegistry:
    """Registry for all available tools."""
    
    def __init__(self):
        self._tools: Dict[str, Callable] = {}
        self._schemas: Dict[str, ToolSchema] = {}
    
    def register(self, func: Callable, description: str,
                 parameter_descriptions: Optional[Dict[str, str]] = None,
                 examples: Optional[List[Dict[str, Any]]] = None):
        """Register a tool function with enhanced schema.
        
        Args:
            func: The tool function to register
            description: Detailed description of what the tool does
            parameter_descriptions: Dict mapping parameter names to descriptions
            examples: List of example calls with descriptions
        """
        name = func.__name__
        self._tools[name] = func
        
        # Extract function signature
        sig = inspect.signature(func)
        params = {}
        required_params = []
        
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
            
            # Get custom description or generate default
            param_desc = "No description"
            if parameter_descriptions and param_name in parameter_descriptions:
                param_desc = parameter_descriptions[param_name]
            else:
                param_desc = f"Parameter: {param_name}"
            
            params[param_name] = {
                "type": json_type,
                "description": param_desc
            }
            
            # Check if parameter is required (no default value)
            if param.default == inspect.Parameter.empty:
                required_params.append(param_name)
        
        schema = ToolSchema(
            name=name,
            description=description,
            parameters={
                "type": "object",
                "properties": params,
                "required": required_params
            },
            examples=examples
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
            function_def = {
                "name": schema.name,
                "description": schema.description,
                "parameters": schema.parameters
            }
            
            # Add examples to description if available
            if schema.examples:
                examples_text = "\n\nExamples:\n"
                for i, ex in enumerate(schema.examples[:3], 1):  # Limit to 3 examples
                    if "description" in ex:
                        examples_text += f"{i}. {ex['description']}\n"
                function_def["description"] += examples_text
            
            schemas.append({
                "type": "function",
                "function": function_def
            })
        return schemas
    
    def list_tools(self) -> List[str]:
        """List all registered tool names."""
        return list(self._tools.keys())


# Global registry instance
registry = ToolRegistry()
