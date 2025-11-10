"""
Generic deep‐merge utility.

Recursively merges two dicts: values in `override` will replace or
merge into `base` (nested dicts are merged, everything else is overwritten).
"""
from typing import Any, Dict

def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Return a new dict by merging `override` on top of `base`.
    - If both base[k] and override[k] are dicts, merge them recursively.
    - Otherwise, override[k] replaces base[k].
    """
    result: Dict[str, Any] = base.copy()
    for key, val in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(val, dict):
            result[key] = deep_merge(result[key], val)
        else:
            result[key] = val
    return result 