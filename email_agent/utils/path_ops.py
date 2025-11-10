"""
Path operation utilities for the Email Agent.

This module contains functions for manipulating nested configuration dictionaries
using dot-notation paths.
"""

from typing import Any, Dict, Optional

def get(obj: Dict[str, Any], path: str, default: Optional[Any] = None) -> Any:
    """
    Retrieve a value from a nested dict using a dot-separated path.
    Raises KeyError if any segment is missing (unless default is provided).
    """
    current: Any = obj
    for segment in path.split('.'):
        if not isinstance(current, dict):
            raise TypeError(f"Cannot traverse '{segment}' in non-dict object when resolving '{path}'")
        if segment in current:
            current = current[segment]
        else:
            if default is not None:
                return default
            raise KeyError(f"Key '{segment}' not found in path '{path}'")
    return current

def assign(config: Dict[str, Any], path: str, value: Any) -> None:
    """
    Assign a value to a nested dictionary using a dot-notation path.
    
    Args:
        config: Dictionary to modify
        path: Dot-notation path (e.g., "llm.model" or "steps.2.id")
        value: Value to assign
        
    Examples:
        >>> config = {"a": {"b": {"c": 1}}}
        >>> assign(config, "a.b.c", 2)
        >>> config
        {"a": {"b": {"c": 2}}}
        
        >>> config = {"steps": [{"id": "step1"}, {"id": "step2"}]}
        >>> assign(config, "steps.1.id", "new_step2")
        >>> config
        {"steps": [{"id": "step1"}, {"id": "new_step2"}]}
    """
    parts = path.split(".")
    current = config
    
    # Navigate to the parent of the target field
    for i, part in enumerate(parts[:-1]):
        # Handle numeric indices for list traversal
        if part.isdigit() and isinstance(current, list):
            idx = int(part)
            if idx >= len(current):
                raise ValueError(f"List index {idx} out of range at path segment '{'.'.join(parts[:i+1])}'")
            current = current[idx]
        elif part not in current:
            current[part] = {}
            current = current[part]
        else:
            current = current[part]
    
    # Set the final value
    last_part = parts[-1]
    if last_part.isdigit() and isinstance(current, list):
        idx = int(last_part)
        if idx >= len(current):
            raise ValueError(f"List index {idx} out of range at path '{path}'")
        current[idx] = value
    else:
        current[last_part] = value 