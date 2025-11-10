"""
Utilities for processing spintax templates for email generation.

Spintax is a format for creating text with randomized variations, which helps avoid
email filtering systems and create more natural-sounding messages.

Format examples:
- Simple choice: "{Option 1|Option 2|Option 3}"
- Nested choice: "{Hello|Hi|Hey} {there|friend}"
- Variable insertion: "{{variable_name}}"

This module also handles special SmartLead built-in spintax variables:
- sl_time_of_day: Morning, Afternoon, Evening based on recipient's timezone
- sl_time_of_day_cap: Same as above but capitalized (Morning, Afternoon, Evening)
- sl_day_of_week: Current day of the week in recipient's timezone
"""

import re
import random
import datetime
import logging
from typing import Dict, Any, Set, List, Tuple, Optional, Match
import importlib.util
import sys
from pathlib import Path


logger = logging.getLogger(__name__)


def get_smartlead_variable(var_name: str) -> str:
    """
    Simulate SmartLead built-in variables.
    In a real implementation, these might come from the SmartLead API.
    
    Args:
        var_name: Name of the SmartLead variable
        
    Returns:
        Value for the requested variable
    """
    now = datetime.datetime.now()
    hour = now.hour
    
    smartlead_vars = {
        "sl_time_of_day": "morning" if 5 <= hour < 12 else "afternoon" if 12 <= hour < 18 else "evening",
        "sl_time_of_day_cap": "Morning" if 5 <= hour < 12 else "Afternoon" if 12 <= hour < 18 else "Evening",
        "sl_day_of_week": now.strftime("%A"),
    }
    
    if var_name in smartlead_vars:
        return smartlead_vars[var_name]
    else:
        logger.warning(f"Unknown SmartLead variable: {var_name}")
        return f"{{{{unknown_var:{var_name}}}}}"


def process_simple_spintax(text: str) -> str:
    """
    Process simple spintax format {option1|option2|option3}.
    This is a helper function for the main process_spintax function.
    
    Args:
        text: Text containing spintax
        
    Returns:
        Text with spintax resolved (one random option chosen)
    """
    def replace_spintax(match: Match) -> str:
        # Get the options and pick one randomly
        options = match.group(1).split('|')
        return random.choice(options).strip()
    
    # Find all non-nested spintax patterns and replace them
    pattern = r'{([^{}]*(?:\|[^{}]*)+)}'
    # Continue replacing until all patterns are gone (handles nesting)
    while re.search(pattern, text):
        text = re.sub(pattern, replace_spintax, text)
    
    return text


def load_spintax_template(template_path: str) -> str:
    """
    Load a spintax template from a Python file.
    
    Args:
        template_path: Path to the spintax template Python file
        
    Returns:
        The spintax template as a string
    
    Raises:
        ValueError: If template file can't be loaded or doesn't contain an email_spintax variable
    """
    try:
        # Import the module to get the email_spintax variable
        module_name = Path(template_path).stem
        spec = importlib.util.spec_from_file_location(module_name, template_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        
        # Extract the email_spintax variable
        if not hasattr(module, 'email_spintax'):
            raise ValueError(f"The module {template_path} does not contain an 'email_spintax' variable")
        
        content = module.email_spintax
        return content
    except Exception as e:
        abs_path = Path(template_path).absolute()
        raise ValueError(f"Failed to import spintax template module {template_path}: {e}\nAbsolute path: {abs_path}")


def process_spintax(spintax_template: str, contact_data: Dict[str, Any]) -> str:
    """
    Process a spintax template by:
    1. Replacing {{var}} placeholders with values from contact_data
    2. Processing spintax {option1|option2|option3} by randomly selecting one option
    
    Args:
        spintax_template: The spintax template string
        contact_data: Dictionary with values to replace variables in the template
        
    Returns:
        Processed email text with all variables replaced and spintax resolved
        
    Raises:
        ValueError: If variables are missing from contact_data
    """
    # Find all template variables
    template_vars = set(re.findall(r'\{\{\s*(.*?)\s*\}\}', spintax_template))
    
    # Clean up any BOM characters from variables and contact data
    cleaned_data = {k.strip('\ufeff'): v for k, v in contact_data.items()}
    template_vars = {v.strip('\ufeff') for v in template_vars}
    
    # Process SmartLead built-in variables first
    for var in list(template_vars):
        if var.startswith('sl_'):
            pattern = r'\{\{\s*' + re.escape(var) + r'\s*\}\}'
            spintax_template = re.sub(pattern, get_smartlead_variable(var), spintax_template)
            template_vars.remove(var)
    
    # Check that all required variables are present in the contact data
    missing_vars = [v for v in template_vars if v not in cleaned_data]
    if missing_vars:
        available_cols = ', '.join(sorted(cleaned_data.keys()))
        raise ValueError(f"Template variables not found in CSV data: {', '.join(missing_vars)}. Available columns:\n {available_cols}")
    
    # Replace each variable with its value
    for var in template_vars:
        pattern = r'\{\{\s*' + re.escape(var) + r'\s*\}\}'
        spintax_template = re.sub(pattern, str(cleaned_data[var]), spintax_template)
    
    # Process spintax options (randomly select from alternatives)
    final_text = process_simple_spintax(spintax_template)
    
    return final_text 