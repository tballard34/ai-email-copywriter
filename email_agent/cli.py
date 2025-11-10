"""
Command‑line interface for the Email Agent using only:
  --config       Path to the manifest YAML
  --set          Dot‑path override (repeatable)
  --start-step-id   Step ID to resume from
  --end-step-id     Step ID to end at (inclusive)
"""

import argparse
from typing import Any, Dict

def parse_arguments() -> Dict[str, Any]:
    parser = argparse.ArgumentParser(
        description="Email Agent — minimal CLI (config, set, start-step-id, end-step-id)"
    )
    parser.add_argument(
        "--config",
        type=str,
        # default="email_agent/config/user_config/user_config_trent_email4.yaml",
        # default="email_agent/config/user_config/user_config_trent_no_pplx.yaml",
        default="email_agent/config/user_config/user_config_trent_2.yaml",
        help="Path to manifest YAML (default: user_config.yaml)",
    )
    parser.add_argument(
        "--set",
        dest="overrides",
        action="append",
        default=[],  # type: List[str]
        help="Override a value via dot‑path, e.g. steps.research.overrides.llm.temperature=0.7",
    )
    parser.add_argument(
        "--start-step-id",
        dest="start_step_id",
        type=str,
        default=None,
        help="Step ID to resume the run from",
    )
    parser.add_argument(
        "--end-step-id",
        dest="end_step_id",
        type=str,
        default=None,
        help="Step ID to end the run at (inclusive)",
    )

    args = parser.parse_args()

    # Parse each --set entry into a dict { 'a.b.c': 'value', ... }
    override_dict: Dict[str, Any] = {}
    for entry in args.overrides:
        if "=" not in entry:
            parser.error(f"Invalid --set argument '{entry}'; must be in form path.to.key=value")
        path, val = entry.split("=", 1)
        override_dict[path] = val

    return {
        "config_path": args.config,
        "overrides": override_dict,
        "start_step_id": args.start_step_id,
        "end_step_id": args.end_step_id,
    }
