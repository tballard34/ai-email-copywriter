import logging
from typing import Dict, Any, Optional, Type, Tuple, Union

from pydantic import BaseModel

from .openai.call_openai import query_openai, query_openai_async
from .gemini.call_gemini import query_gemini, query_gemini_async
from .deepseek.call_deepseek import query_deepseek, query_deepseek_async
from .xai.call_xai import query_xai, query_xai_async
from .perplexity.call_perplexity import query_perplexity, query_perplexity_async

logger = logging.getLogger(__name__)


def query_llm(
    user_prompt: str,
    model_provider: str,
    model: str,
    config_dict: Optional[Dict[str, Any]] = None,
    mock_mode: bool = False,
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
    **provider_specific_args,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Route the query to the appropriate LLM provider based on the model_provider.

    Args:
        user_prompt: The user prompt to send to the LLM.
        model_provider: The provider to use ('openai', 'gemini', 'deepseek', 'xai', 'perplexity')
        model: The model name to use
        config_dict: Optional configuration object containing API keys and other settings
        mock_mode: Whether to run in mock mode (default: False)
        temperature: Optional temperature for model generation
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Optional API key override. If not provided, will be retrieved from config
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set the context for the model (OpenAI only)
        **provider_specific_args: Additional arguments specific to certain providers

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None
    """
    logger.info(f"Routing query to {model_provider} provider using model {model}")
    
    # If API key not explicitly provided, get it from config
    if not api_key and not mock_mode and config_dict:
        try:
            api_dict = config_dict.get("api", {})
            if model_provider == "openai" and "openai_api_key" in api_dict:
                api_key = api_dict["openai_api_key"]
            elif model_provider == "gemini" and "gemini_api_key" in api_dict:
                api_key = api_dict["gemini_api_key"]
            elif model_provider == "deepseek" and "deepseek_api_key" in api_dict:
                api_key = api_dict["deepseek_api_key"]
            elif model_provider == "xai" and "xai_api_key" in api_dict:
                api_key = api_dict["xai_api_key"]
            elif model_provider == "perplexity" and "perplexity_api_key" in api_dict:
                api_key = api_dict["perplexity_api_key"]
        except (KeyError, TypeError):
            # Handle case where config doesn't have expected structure
            logger.error(f"Config object doesn't have expected structure for {model_provider}. Check API keys.")
            raise ValueError(f"API key for {model_provider} is missing or configuration is invalid. Please check your configuration.")
        
        if not api_key:
            logger.error(f"No API key found in config for provider: {model_provider}.")
            raise ValueError(f"API key for {model_provider} is required but not provided. Please add the API key to your configuration.")
    
    if model_provider == "openai":
        return query_openai(
            user_prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "gemini":
        return query_gemini(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "deepseek":
        return query_deepseek(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "xai":
        return query_xai(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "perplexity":
        # Extract perplexity-specific arguments
        include_sources = provider_specific_args.get("include_sources", True)
        search_context_size = provider_specific_args.get("search_context_size", "medium")
        
        return query_perplexity(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature if temperature is not None else 0.7,
            max_tokens=max_tokens,
            api_key=api_key,
            include_sources=include_sources,
            search_context_size=search_context_size,
            system_prompt=system_prompt,
        )
    else:
        logger.error(f"Invalid model provider: {model_provider}. Supported providers are 'openai', 'gemini', 'deepseek', 'xai', and 'perplexity'.")
        raise ValueError(f"Invalid model provider: {model_provider}. Supported providers are 'openai', 'gemini', 'deepseek', 'xai', and 'perplexity'.")


async def query_llm_async(
    user_prompt: str,
    model_provider: str,
    model: str,
    config_dict: Optional[Dict[str, Any]] = None,
    mock_mode: bool = False,
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
    **provider_specific_args,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Route the async query to the appropriate LLM provider based on the model_provider.

    Args:
        user_prompt: The user prompt to send to the LLM.
        model_provider: The provider to use ('openai', 'gemini', 'deepseek', 'xai', 'perplexity')
        model: The model name to use
        config_dict: Optional configuration object containing API keys and other settings
        mock_mode: Whether to run in mock mode (default: False)
        temperature: Optional temperature for model generation
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Optional API key override. If not provided, will be retrieved from config
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set the context for the model (OpenAI only)
        **provider_specific_args: Additional arguments specific to certain providers

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None
    """
    logger.info(f"Routing async query to {model_provider} provider using model {model}")
    
    # If API key not explicitly provided, get it from config
    if not api_key and not mock_mode and config_dict:
        try:
            api_dict = config_dict.get("api", {})
            if model_provider == "openai" and "openai_api_key" in api_dict:
                api_key = api_dict["openai_api_key"]
            elif model_provider == "gemini" and "gemini_api_key" in api_dict:
                api_key = api_dict["gemini_api_key"]
            elif model_provider == "deepseek" and "deepseek_api_key" in api_dict:
                api_key = api_dict["deepseek_api_key"]
            elif model_provider == "xai" and "xai_api_key" in api_dict:
                api_key = api_dict["xai_api_key"]
            elif model_provider == "perplexity" and "perplexity_api_key" in api_dict:
                api_key = api_dict["perplexity_api_key"]
        except (KeyError, TypeError):
            # Handle case where config doesn't have expected structure
            logger.error(f"Config object doesn't have expected structure for {model_provider}. Check API keys.")
            raise ValueError(f"API key for {model_provider} is missing or configuration is invalid. Please check your configuration.")
        
        if not api_key:
            logger.error(f"No API key found in config for provider: {model_provider}.")
            raise ValueError(f"API key for {model_provider} is required but not provided. Please add the API key to your configuration.")
    
    if model_provider == "openai":
        return await query_openai_async(
            user_prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "gemini":
        return await query_gemini_async(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "deepseek":
        return await query_deepseek_async(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "xai":
        return await query_xai_async(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=api_key,
            structured_output=structured_output,
            system_prompt=system_prompt,
        )
    elif model_provider == "perplexity":
        # Extract perplexity-specific arguments
        include_sources = provider_specific_args.get("include_sources", True)
        search_context_size = provider_specific_args.get("search_context_size", "medium")
        
        return await query_perplexity_async(
            prompt=user_prompt,
            mock_mode=mock_mode,
            model=model,
            temperature=temperature if temperature is not None else 0.7,
            max_tokens=max_tokens,
            api_key=api_key,
            include_sources=include_sources,
            search_context_size=search_context_size,
            system_prompt=system_prompt,
        )
    else:
        logger.error(f"Invalid model provider: {model_provider}. Supported providers are 'openai', 'gemini', 'deepseek', 'xai', and 'perplexity'.")
        raise ValueError(f"Invalid model provider: {model_provider}. Supported providers are 'openai', 'gemini', 'deepseek', 'xai', and 'perplexity'.")
