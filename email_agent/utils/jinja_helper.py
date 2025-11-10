"""
Jinja2 template handler for Email Agent.

This module provides a JinjaTemplateHandler class that manages Jinja2 templates,
including loading, validating, and rendering templates with variables.
"""

import os
import re
import logging
from datetime import datetime
from typing import Dict, Any, Set, Optional, Union
from pathlib import Path

import jinja2
from jinja2 import Environment, FileSystemLoader, BaseLoader, meta, Template

logger = logging.getLogger(__name__)

class JinjaTemplateHandler:
    """
    Handler for Jinja2 templates.
    
    This class provides methods for loading and rendering Jinja2 templates,
    with support for validating template variables and rendering datetime variables.
    """

    def __init__(self):
        """Initialize the JinjaTemplateHandler."""
        # Create a Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader("."),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Add custom filters
        self.env.filters['date'] = self._date_filter
        self.env.filters['datetime'] = self._datetime_filter
        
    def _date_filter(self, dt=None, format='%Y-%m-%d'):
        """
        Filter for formatting dates.
        
        Args:
            dt: Optional datetime object (defaults to current time if None)
            format: Date format string (default: '%Y-%m-%d')
            
        Returns:
            Formatted date string
        """
        if dt is None:
            dt = datetime.now()
        return dt.strftime(format)
    
    def _datetime_filter(self, dt=None, format='%Y-%m-%d_%H-%M-%S'):
        """
        Filter for formatting datetimes.
        
        Args:
            dt: Optional datetime object (defaults to current time if None)
            format: Datetime format string (default: '%Y-%m-%d_%H-%M-%S')
            
        Returns:
            Formatted datetime string
        """
        if dt is None:
            dt = datetime.now()
        return dt.strftime(format)
    
    def render_string(self, template_str: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Render a template string with provided context variables.
        
        Args:
            template_str: The template string containing Jinja2 syntax
            context: Dictionary of variables to use in template rendering (optional)
            
        Returns:
            Rendered template string
        
        Raises:
            jinja2.exceptions.TemplateError: If there's an error in the template
        """
        # Use provided context or create empty dict if None
        context = context or {}
        
        template = self.env.from_string(template_str)
        return template.render(**context)
    
    def render_path(self, path_template: str) -> str:
        """
        Render a path string with special handling for date/time placeholders.
        
        This method automatically provides current date/time values for templates.
        
        Args:
            path_template: String containing template variables, e.g.,
                           "path/to/{{ now|datetime('%Y-%m-%d') }}/file.txt"
            
        Returns:
            Rendered path string with all variables resolved
        """
        context = {
            'now': datetime.now(),
        }
        return self.render_string(path_template, context)
    
    def get_template_variables(self, template_str: str) -> Set[str]:
        """
        Extract all variables used in a template string.
        
        Args:
            template_str: The template string
            
        Returns:
            Set of variable names used in the template
        """
        parsed_content = self.env.parse(template_str)
        variables = meta.find_undeclared_variables(parsed_content)
        return variables 