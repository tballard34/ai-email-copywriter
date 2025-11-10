"""
Maps step type strings to their corresponding Step classes.
"""

from typing import Type, Dict, Any

# Import your step classes here
# Assuming they exist at these paths, adjust if necessary
from email_agent.email_research_agent import EmailResearchAgent
from email_agent.email_copy_agent import EmailCopyAgent
from email_agent.email_writer import EmailWriter
from email_agent.base_step import BaseStep

# Define the base Step type hint
StepClass = Type[BaseStep]

# The actual registry map
STEP_REGISTRY: Dict[str, StepClass] = {
    "research": EmailResearchAgent,
    "copy": EmailCopyAgent,
    "writer": EmailWriter,
    # Add new step types here, e.g.:
    # "summarize": SummarizeStep,
}

def get_step_class(step_type: str) -> StepClass:
    """Looks up and returns the step class for a given type string."""
    if step_type not in STEP_REGISTRY:
        raise ValueError(f"Unknown step type '{step_type}'. Available types: {list(STEP_REGISTRY.keys())}")
    return STEP_REGISTRY[step_type] 