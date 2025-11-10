"""
YAML loader for the Email Agent.

Reads the user's YAML config (default: user_config.yaml),
expands any ${ENV_VAR} references, and returns a plain Python dict.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional, Union
from datetime import datetime

import yaml

# Default path to the user configuration file
DEFAULT_CONFIG_PATH = Path(__file__).parent / "user_config" / "user_config.yaml"

def load_user_config(
    config_path: Optional[Union[str, Path]] = None
) -> Dict[str, Any]:
    """
    Load configuration from a YAML file, expanding ${...} environment variables.

    Args:
        config_path: Optional path to the YAML file. If None, uses DEFAULT_CONFIG_PATH.

    Returns:
        A dict representation of the YAML config (empty if file is missing or invalid).
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    try:
        raw_yaml = path.read_text()
    except FileNotFoundError:
        # No user config found → return empty dict
        return {}

    # Expand ${VAR} / $VAR placeholders using os.environ
    expanded_yaml = os.path.expandvars(raw_yaml)

    try:
        parsed = yaml.safe_load(expanded_yaml)
    except yaml.YAMLError as e:
        raise RuntimeError(f"Failed to parse YAML at {path}: {e}")

    # Ensure we always return a dict
    return parsed if isinstance(parsed, dict) else {}

def process_jinja_templates_in_paths(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process any Jinja2 templates in path values of the config.
    
    This function looks for path values in the config that contain
    Jinja2 template syntax ({{ ... }}) and processes them.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Updated configuration with processed template paths
    """
    # Import here to avoid circular imports
    import sys
    import logging
    from importlib import import_module
    
    logger = logging.getLogger(__name__)
    
    # Try to import the JinjaTemplateHandler class
    try:
        # Relative import to avoid hardcoding the full path
        from email_agent.utils.jinja_helper import JinjaTemplateHandler
        template_handler = JinjaTemplateHandler()
    except ImportError:
        # If not found, return the config unchanged
        logger.warning(
            "JinjaTemplateHandler not found, Jinja templates in paths will not be processed."
        )
        return config
    
    # Copy the config to avoid modifying the original
    processed_config = config.copy()
    
    # Create a global context with NOW that will be shared across all template renderings
    # This ensures that the same timestamp is used everywhere
    global_context = {
        'now': datetime.now(),
    }
    
    # Add a registry of rendered paths to handle template dependencies
    path_registry = {}
    
    # Store all default paths that contain step.id for later processing
    default_paths_with_step_id = {}
    
    # First pass: Process global defaults (except those with step.id references)
    if "defaults" in processed_config and "paths" in processed_config["defaults"]:
        paths_section = processed_config["defaults"]["paths"]
        for step_type, step_paths in paths_section.items():
            if isinstance(step_paths, dict):
                # Check if paths contain step.id references and store for later
                for path_key, path_value in step_paths.items():
                    if isinstance(path_value, str) and "{{" in path_value and "}}" in path_value:
                        if "step.id" in path_value:
                            # Store for later processing with actual step IDs
                            if step_type not in default_paths_with_step_id:
                                default_paths_with_step_id[step_type] = {}
                            default_paths_with_step_id[step_type][path_key] = path_value
                        else:
                            # Process paths without step.id references
                            processed_path = template_handler.render_string(path_value, global_context)
                            paths_section[step_type][path_key] = processed_path
                            path_registry[f"defaults.paths.{step_type}.{path_key}"] = processed_path
    
    # Second pass: Process step-specific overrides and apply step IDs to default paths
    if "steps" in processed_config:
        for i, step in enumerate(processed_config["steps"]):
            step_id = step.get("id")
            step_type = step.get("type")
            
            # Create a context specific to this step
            step_context = {**global_context, 'step': step}
            
            # First, process default paths that contain step.id for this specific step
            if step_type and step_type in default_paths_with_step_id:
                if "defaults" not in processed_config:
                    processed_config["defaults"] = {}
                if "paths" not in processed_config["defaults"]:
                    processed_config["defaults"]["paths"] = {}
                if step_type not in processed_config["defaults"]["paths"]:
                    processed_config["defaults"]["paths"][step_type] = {}
                
                # Create step-specific version of default paths
                for path_key, path_template in default_paths_with_step_id[step_type].items():
                    processed_path = template_handler.render_string(path_template, step_context)
                    
                    # Store in step overrides if not already present
                    if "overrides" not in step:
                        step["overrides"] = {}
                    if "paths" not in step["overrides"]:
                        step["overrides"]["paths"] = {}
                    if step_type not in step["overrides"]["paths"]:
                        step["overrides"]["paths"][step_type] = {}
                    
                    # Only set if not explicitly overridden in the step
                    if path_key not in step["overrides"]["paths"][step_type]:
                        step["overrides"]["paths"][step_type][path_key] = processed_path
                    
                    # Register the path for dependencies
                    path_registry[f"steps.{i}.{step_type}.{path_key}"] = processed_path
            
            # Now process the step's own overrides
            if "overrides" in step and "paths" in step["overrides"]:
                if step_type and step_type in step["overrides"]["paths"]:
                    step_paths = step["overrides"]["paths"][step_type]
                    if isinstance(step_paths, dict):
                        # Process output paths first
                        if "output" in step_paths:
                            output_path = step_paths["output"]
                            if isinstance(output_path, str) and "{{" in output_path and "}}" in output_path:
                                processed_path = template_handler.render_string(output_path, step_context)
                                step["overrides"]["paths"][step_type]["output"] = processed_path
                                path_registry[f"steps.{i}.overrides.paths.{step_type}.output"] = processed_path
                        
                        # Then process input paths
                        if "input" in step_paths:
                            input_path = step_paths["input"]
                            if isinstance(input_path, str) and "{{" in input_path and "}}" in input_path:
                                processed_path = template_handler.render_string(input_path, step_context)
                                step["overrides"]["paths"][step_type]["input"] = processed_path
                                path_registry[f"steps.{i}.overrides.paths.{step_type}.input"] = processed_path
                        
                        # Process any other paths in the step override
                        for key, value in step_paths.items():
                            if key not in ["input", "output"] and isinstance(value, str) and "{{" in value and "}}" in value:
                                processed_path = template_handler.render_string(value, step_context)
                                step["overrides"]["paths"][step_type][key] = processed_path
                                path_registry[f"steps.{i}.overrides.paths.{step_type}.{key}"] = processed_path
    
    # Create a map of possible input directory prefixes and their rendered equivalents
    prefix_map = {}
    for key, value in path_registry.items():
        if key.endswith(".output") and isinstance(value, str):
            # If this is an output directory that might be used as an input prefix
            prefix_map[value] = value  # Map it to itself for direct matches
            # Also handle wildcard patterns
            if not value.endswith("/*"):
                prefix_map[value + "/*"] = value + "/*"
    
    # Helper function to fix paths that include /* wildcards
    def fix_path_wildcard(path, prefix_map):
        if not path or not isinstance(path, str):
            return path
            
        for prefix, replacement in prefix_map.items():
            if path.startswith(prefix):
                # Replace the prefix with the replacement
                return path.replace(prefix, replacement, 1)
        return path
    
    # Third pass - fix any input paths that might need the correct output path
    if "defaults" in processed_config and "paths" in processed_config["defaults"]:
        paths_section = processed_config["defaults"]["paths"]
        for step_type, step_paths in paths_section.items():
            if isinstance(step_paths, dict) and "input" in step_paths:
                input_path = step_paths["input"]
                fixed_path = fix_path_wildcard(input_path, prefix_map)
                if fixed_path != input_path:
                    logger.debug(f"Fixed input path dependency: {input_path} -> {fixed_path}")
                    paths_section[step_type]["input"] = fixed_path
    
    # Do the same for step overrides
    if "steps" in processed_config:
        for i, step in enumerate(processed_config["steps"]):
            if "overrides" in step and "paths" in step["overrides"]:
                step_type = step.get("type")
                if step_type and step_type in step["overrides"]["paths"]:
                    step_paths = step["overrides"]["paths"][step_type]
                    if isinstance(step_paths, dict) and "input" in step_paths:
                        input_path = step_paths["input"]
                        fixed_path = fix_path_wildcard(input_path, prefix_map)
                        if fixed_path != input_path:
                            logger.debug(f"Fixed input path dependency in step {i}: {input_path} -> {fixed_path}")
                            step["overrides"]["paths"][step_type]["input"] = fixed_path
    
    # Store the timestamp used for all paths in the config so other parts of the code can access it
    if "defaults" not in processed_config:
        processed_config["defaults"] = {}
    if "_meta" not in processed_config["defaults"]:
        processed_config["defaults"]["_meta"] = {}
    
    # Save the timestamp and rendered paths for potential use elsewhere
    processed_config["defaults"]["_meta"]["template_timestamp"] = global_context["now"].strftime("%Y-%m-%d_%H-%M-%S")
    processed_config["defaults"]["_meta"]["rendered_paths"] = path_registry
    
    return processed_config 