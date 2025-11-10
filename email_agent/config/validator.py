"""
Schema validation for the Email Agent manifest.

Uses Pydantic to enforce:
- required fields per section/step type
- forbidding unknown keys (with "did you mean…?" hints)
- friendly error messages on missing or extra fields
"""

import difflib
from typing import Any, Dict, List
from pydantic import BaseModel, ValidationError, Extra


class APIConfig(BaseModel):
    openai_api_key: str
    perplexity_api_key: str

    class Config:
        extra = Extra.forbid


class LLMConfig(BaseModel):
    model_provider: str
    model: str
    temperature: float
    max_tokens: int

    class Config:
        extra = Extra.forbid


class ProcessingConfig(BaseModel):
    start_row: int
    end_row: int
    run_parallel: bool
    batch_size: int

    class Config:
        extra = Extra.forbid


class ModeConfig(BaseModel):
    live_mode: bool

    class Config:
        extra = Extra.forbid


class PathsItem(BaseModel):
    input: str
    output: str
    prompt: str | None = None
    spintax: str | None = None

    class Config:
        extra = Extra.forbid


class DefaultsConfig(BaseModel):
    llm: LLMConfig
    processing: ProcessingConfig
    paths: Dict[str, PathsItem]
    mode: ModeConfig

    class Config:
        extra = Extra.forbid


class StepConfig(BaseModel):
    id: str
    type: str
    overrides: Dict[str, Any]

    class Config:
        extra = Extra.forbid


class Manifest(BaseModel):
    api: APIConfig
    defaults: DefaultsConfig
    steps: List[StepConfig]

    class Config:
        extra = Extra.forbid


def validate_manifest(manifest_dict: Dict[str, Any]) -> Manifest:
    """
    Validate a raw manifest dict against our Pydantic models.
    Raises RuntimeError on any schema violation, with hints for unknown keys.
    """
    try:
        return Manifest.parse_obj(manifest_dict)
    except ValidationError as exc:
        errors: List[str] = []
        for err in exc.errors():
            loc = ".".join(str(x) for x in err["loc"])
            msg = err["msg"]
            # If it's an extra-field error, offer a did-you-mean hint
            if err["type"] == "value_error.extra":
                bad_key = err["ctx"]["field"] if err["ctx"] else err["loc"][-1]
                # suggest only against top-level keys for simplicity
                candidates = Manifest.__fields__.keys()
                suggestion = difflib.get_close_matches(bad_key, candidates, n=1)
                if suggestion:
                    msg += f" (did you mean '{suggestion[0]}'?)"
            errors.append(f"{loc}: {msg}")
        raise RuntimeError("Configuration validation failed:\n" + "\n".join(errors)) 