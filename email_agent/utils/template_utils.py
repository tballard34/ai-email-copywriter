"""
Template utilities for processing template files
"""

import re
import logging
import importlib.util
import sys
from typing import Dict, Any, Set
from pathlib import Path


def process_template(template_path: str, params: Dict[str, Any]) -> str:
    """
    Process a template file by replacing {{var}} placeholders with values from params.
    
    Args:
        template_path: Path to the template file (.txt) or Python module (.py)
        params: Dictionary with values to replace in the template
        
    Returns:
        Processed template string
        
    Raises:
        ValueError: If template file can't be read or variables are missing from params
    """
    logger = logging.getLogger(__name__)
    logger.debug(f"Processing template: {template_path}")
    
    # Check if this is a Python module (.py file)
    if template_path.endswith('.py'):
        try:
            # Import the module to get the prompt_template variable
            module_name = Path(template_path).stem
            spec = importlib.util.spec_from_file_location(module_name, template_path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # Extract the prompt_template variable
            if not hasattr(module, 'prompt_template'):
                raise ValueError(f"The module {template_path} does not contain a 'prompt_template' variable")
            
            content = module.prompt_template
        except Exception as e:
            abs_path = Path(template_path).absolute()
            raise ValueError(f"Failed to import template module {template_path}: {e}\nAbsolute path: {abs_path}")
    else:
        # Not a Python file
        abs_path = Path(template_path).absolute()
        raise ValueError(f"Template path must be a Python (.py) file: {template_path}\nAbsolute path: {abs_path}")
    
    # Find all template variables, allowing for spaces around the variable name
    template_vars = set(re.findall(r'\{\{\s*(.*?)\s*\}\}', content))
    
    # Clean up any BOM characters from both template variables and parameter keys
    cleaned_params = {k.strip('\ufeff'): v for k, v in params.items()}
    template_vars = {v.strip('\ufeff') for v in template_vars}
    
    # Check that all required variables are present
    missing_vars = [v for v in template_vars if v not in cleaned_params]
    if missing_vars:
        available_cols = ', '.join(sorted(cleaned_params.keys()))
        raise ValueError(f"Template variables not found in CSV data: {', '.join(missing_vars)}. Available columns:\n {available_cols}")
    
    # Replace each variable with its value, handling spaces in the template
    for var in template_vars:
        pattern = r'\{\{\s*' + re.escape(var) + r'\s*\}\}'
        content = re.sub(pattern, str(cleaned_params[var]), content)
    
    return content 