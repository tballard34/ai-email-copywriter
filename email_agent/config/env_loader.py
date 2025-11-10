"""
Loads configuration overrides from environment variables.

Looks for variables starting with CFG__, converts the rest to a
lowercase dot.path (e.g., CFG__LLM__MODEL -> llm.model), and
attempts basic type casting (bool, int, float).
"""

import os
from typing import Any, Dict

ENV_PREFIX = "CFG__"
PATH_SEPARATOR = "__"

def _try_cast(value: str) -> Any:
    """Attempt basic type casting for common config values."""
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value  # Keep as string if no other cast works

def load_env_overrides() -> Dict[str, Any]:
    """
    Scan os.environ for CFG__* variables and return them as a dot-path dict.
    """
    overrides: Dict[str, Any] = {}
    for env_key, env_val in os.environ.items():
        if env_key.startswith(ENV_PREFIX):
            # Remove prefix, convert to lowercase, replace __ with .
            path_key = env_key[len(ENV_PREFIX):].lower().replace(PATH_SEPARATOR, ".")
            overrides[path_key] = _try_cast(env_val)
    return overrides 