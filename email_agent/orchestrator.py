"""
Orchestrates the execution of steps defined in the manifest.
"""

import logging
from typing import Any, Dict, Optional
from datetime import datetime
from jinja2 import Environment, BaseLoader

from email_agent.registry import get_step_class
from email_agent.utils.deep_merge import deep_merge
from email_agent.utils.path_ops import assign

# Assuming you might want a base class later, but not strictly needed now
# from email_agent.base_step import BaseStep

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Runs a pipeline defined by a manifest dictionary.
    """

    def __init__(self):
        # Registry is now looked up dynamically via get_step_class
        self.pipeline_timestamp = None  # Will be set when pipeline starts
        
        # Set up Jinja2 environment
        self.jinja_env = Environment(loader=BaseLoader())
        self.jinja_env.filters['datetime'] = lambda dt, fmt: dt.strftime(fmt)

    def _prepare_step_config(self, defaults: Dict[str, Any], step_overrides: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merges defaults with step-specific overrides, handling nested and dot-path overrides.
        """
        # Start with a copy of defaults
        step_config = defaults.copy()

        # Separate nested overrides from dot-path overrides
        nested_overrides = {}
        dot_path_overrides = {}
        for key, value in step_overrides.items():
            if "." in key:
                dot_path_overrides[key] = value
            else:
                nested_overrides[key] = value

        # Apply nested overrides using deep_merge
        step_config = deep_merge(step_config, nested_overrides)

        # Apply dot-path overrides using assign
        for path, value in dot_path_overrides.items():
            try:
                assign(step_config, path, value)
            except (KeyError, TypeError) as e:
                logger.warning(f"Could not apply dot-path override '{path}={value}': {e}. Skipping.")
                # Potentially raise here if strictness is needed

        return step_config

    def _resolve_templates(self, config_dict: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recursively walks config_dict, resolving Jinja2 {{...}} placeholders using context.
        """
        def resolve_value(value):
            if isinstance(value, str):
                # Check if string contains Jinja2 template syntax
                if '{{' in value and '}}' in value:
                    try:
                        template = self.jinja_env.from_string(value)
                        return template.render(context)
                    except Exception as e:
                        logger.error(f"Failed to resolve template '{value}': {e}")
                        raise
                else:
                    return value
            elif isinstance(value, dict):
                return {k: resolve_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [resolve_value(item) for item in value]
            else:
                return value
        
        return resolve_value(config_dict)

    def run(self, manifest: Dict[str, Any], start_step_id: Optional[str] = None, end_step_id: Optional[str] = None):
        """
        Executes the pipeline steps.

        Args:
            manifest: The fully resolved and validated manifest dictionary.
            start_step_id: The ID of the step to start execution from.
            end_step_id: The ID of the step to end execution at (inclusive).
        """
        if "steps" not in manifest or not isinstance(manifest["steps"], list):
            logger.error("Manifest is missing 'steps' list.")
            return

        # Initialize pipeline timestamp (consistent across all steps)
        self.pipeline_timestamp = datetime.now()
        
        defaults = manifest.get("defaults", {})
        steps = manifest["steps"]
        run_context: Dict[str, Any] = {
            "steps": {},
            "now": self.pipeline_timestamp
        }  # Store outputs and metrics here

        start_index = 0
        end_index = len(steps) - 1  # Default to last step
        
        if start_step_id:
            try:
                start_index = next(i for i, step in enumerate(steps) if step.get("id") == start_step_id)
                logger.info(f"Starting run from step '{start_step_id}' (index {start_index})")
            except StopIteration:
                logger.error(f"Start step ID '{start_step_id}' not found in manifest steps.")
                return
                
        if end_step_id:
            try:
                end_index = next(i for i, step in enumerate(steps) if step.get("id") == end_step_id)
                logger.info(f"Will end run at step '{end_step_id}' (index {end_index})")
            except StopIteration:
                logger.error(f"End step ID '{end_step_id}' not found in manifest steps.")
                return
                
        # Validate that end_index is not before start_index
        if end_index < start_index:
            logger.error(f"End step ID '{end_step_id}' comes before start step ID '{start_step_id}'. Cannot run.")
            return

        for i, step in enumerate(steps):
            if i < start_index:
                logger.debug(f"Skipping step {i+1} ('{step.get('id', 'N/A')}') due to --start-step-id")
                continue
                
            if i > end_index:
                logger.debug(f"Skipping step {i+1} ('{step.get('id', 'N/A')}') due to --end-step-id")
                continue

            step_id = step.get("id")
            step_type = step.get("type")
            step_overrides = step.get("overrides", {})

            if not step_id or not step_type:
                logger.error(f"Step {i+1} is missing 'id' or 'type'. Skipping.")
                continue

            logger.info(f"--- Running Step {i+1}: ID='{step_id}', Type='{step_type}' ---")

            try:
                # 1. Prepare Config: Merge defaults and overrides
                step_config_merged = self._prepare_step_config(defaults, step_overrides)

                # 2. Create step-specific context for template resolution
                step_context = {
                    **run_context,
                    "step": {"id": step_id}
                }

                # 3. Resolve Templates using Jinja2
                step_config_resolved = self._resolve_templates(step_config_merged, step_context)

                # Add API keys from the top level if not overridden
                step_config_resolved.setdefault("api", manifest.get("api", {}))

                # 4. Get Step Class
                StepClass = get_step_class(step_type)

                # 5. Instantiate Step
                #    (Step __init__ needs to accept a dict)
                logger.debug(f"config_dict: {step_config_resolved}")
                step_instance = StepClass(config_dict=step_config_resolved)  # Pass resolved config

                # 6. Execute Step
                #    (Step execute method needs to return a dict, e.g., {"output_dir": ...})
                logger.debug(f"Executing step for step '{step_id}'...")
                step_result: Dict[str, Any] = step_instance.execute()  # Call the standardized method
                logger.debug(f"Step for step '{step_id}' finished.")

                # 7. Update Context
                run_context["steps"][step_id] = step_result  # Store step's return value
                logger.info(f"Step '{step_id}' completed successfully.")
                # Log key results if available, e.g., output path
                if output_csv := step_result.get("output_csv"):
                    logger.info(f"  Output CSV generated at: {output_csv}")
                
                # Stop the pipeline if processed count is zero
                if step_result.get("processed_count", 1) == 0:
                    logger.error("Processed count is zero. Stopping pipeline.")
                    break

            except Exception as e:
                logger.error(f"!!! Step '{step_id}' failed: {e}", exc_info=True)
                # Decide whether to stop or continue (add --continue-on-error flag later?)
                logger.error("Stopping pipeline due to error.")
                break  # Stop on first error for now
                
            # Check if we've reached the end step
            if i == end_index:
                logger.info(f"Reached end step ID '{step_id}'. Stopping pipeline as requested.")
                break
        else:
            logger.info("--- Pipeline finished successfully ---")
