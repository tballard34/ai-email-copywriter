import json
import logging
from typing import Dict, Any, Optional, Union, Tuple, List, Literal

from openai import OpenAI, AsyncOpenAI

logger = logging.getLogger(__name__)

# Pricing constants for different models and context sizes
PRICING = {
    "sonar-pro": {
        "input_tokens_per_million": {"high": 3.0, "medium": 3.0, "low": 3.0},
        "output_tokens_per_million": {"high": 15.0, "medium": 15.0, "low": 15.0},
        "price_per_1000_requests": {"high": 14.0, "medium": 10.0, "low": 6.0},
    },
    "sonar": {
        "input_tokens_per_million": {"high": 1.0, "medium": 1.0, "low": 1.0},
        "output_tokens_per_million": {"high": 1.0, "medium": 1.0, "low": 1.0},
        "price_per_1000_requests": {"high": 12.0, "medium": 8.0, "low": 5.0},
    },
}


def query_perplexity(
    prompt: str,
    mock_mode: bool = False,
    model: str = "sonar",
    temperature: float = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    include_sources: bool = True,
    search_context_size: Literal["low", "medium", "high"] = "medium",
    system_prompt: Optional[str] = None
) -> Union[Tuple[str, Dict[str, Any]], Tuple[str, List[str], Dict[str, Any]]]:
    """
    Send a prompt to Perplexity AI's API and get the response.
    Uses OpenAI's client with Perplexity's base URL.

    Args:
        prompt: The research prompt to send to Perplexity.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "sonar")
        temperature: Temperature for model generation (default: 0.7)
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Perplexity API key
        include_sources: Whether to include sources/citations in the response (default: True)
        search_context_size: Size of search context - "low", "medium", or "high" (default: "medium")
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple containing (content, pricing_info) or (content, citations, pricing_info)
    """
    logger.info("Querying Perplexity AI")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock Perplexity response")
        # Return default mock response
        mock_response = _get_default_mock_response(include_sources)
        mock_content = mock_response["choices"][0]["message"]["content"]
        
        mock_pricing = {
            "input_tokens": 100,
            "output_tokens": 200,
            "model": model,
            "search_context_size": search_context_size,
            "input_token_cost": 0.0001,  # Mock cost for input tokens
            "output_token_cost": 0.0002,  # Mock cost for output tokens
            "total_token_cost": 0.0003,  # Mock total token cost
            "search_cost": 0.008,  # Mock cost for search
            "total_cost": 0.0083,  # Mock total cost
        }

        if include_sources:
            mock_citations = mock_response["citations"]
            return mock_content, mock_citations, mock_pricing
        else:
            return mock_content, mock_pricing

    # Validate API key format
    if not api_key or not api_key.startswith("pplx-"):
        logger.error("Invalid Perplexity API key format. Keys should start with 'pplx-'")
        raise ValueError("Invalid Perplexity API key format. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using Perplexity API key: {masked_key}")

    # Initialize the OpenAI client with Perplexity's base URL
    client = OpenAI(api_key=api_key, base_url="https://api.perplexity.ai")

    # Create messages for the API call
    messages = []
    
    # Only add system message if system_prompt is provided
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    # Add user message
    messages.append({"role": "user", "content": prompt})

    # Prepare additional parameters
    completion_params = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": messages,
        "web_search_options": {"search_context_size": search_context_size},
    }

    logger.debug(f"Using model: {model}")
    logger.debug(f"Completion parameters: {json.dumps(completion_params, indent=2)}")

    try:
        logger.debug("Sending request to Perplexity API using OpenAI client...")

        response = client.chat.completions.create(**completion_params)

        # Log the response status and model info
        logger.debug(f"Response model: {response.model}")
        logger.debug(f"Response usage: {response.usage}")

        # Extract the content from the response
        content = response.choices[0].message.content

        # Calculate pricing
        pricing_info = _calculate_pricing(
            model=model,
            search_context_size=search_context_size,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens
        )

        # Check if citations are included in the response
        citations = getattr(response, "citations", None)

        # Return content, optional citations, and pricing
        if include_sources and citations:
            return content, citations, pricing_info
        else:
            return content, pricing_info

    except Exception as e:
        logger.error(f"Error querying Perplexity AI: {str(e)}")
        error_message = str(e)

        if "401" in error_message:
            logger.error("Authentication failed (401). This usually means one of the following:")
            logger.error("1. Your API key has run out of credits - check your Perplexity dashboard")
            logger.error("2. Your API key has been invalidated or expired")
            logger.error("3. You need to register a payment method in your Perplexity account")
            logger.error("\nPlease visit https://docs.perplexity.ai/ to check your account status")
            raise ValueError("Perplexity API key authentication failed. Please check your account status and credits.")
        elif "429" in error_message:
            logger.error("Rate limit exceeded (429). You've made too many requests.")
            logger.error("Consider adding a delay between requests or upgrading your Perplexity plan.")
            raise ValueError("Perplexity API rate limit exceeded.")

        raise


async def query_perplexity_async(
    prompt: str,
    mock_mode: bool = False,
    model: str = "sonar",
    temperature: float = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    include_sources: bool = True,
    search_context_size: Literal["low", "medium", "high"] = "medium",
    system_prompt: Optional[str] = None
) -> Union[Tuple[str, Dict[str, Any]], Tuple[str, List[str], Dict[str, Any]]]:
    """
    Send a prompt to Perplexity AI's API asynchronously and get the response.
    Uses AsyncOpenAI's client with Perplexity's base URL.

    Args:
        prompt: The research prompt to send to Perplexity.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "sonar")
        temperature: Temperature for model generation (default: 0.7)
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Perplexity API key
        include_sources: Whether to include sources in the response (default: True)
        search_context_size: Size of search context - "low", "medium", or "high" (default: "medium")
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple containing (content, pricing_info) or (content, citations, pricing_info)
    """
    # If in mock mode, return a fake response immediately
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock Perplexity response")
        # Return default mock response
        mock_response = _get_default_mock_response(include_sources)
        mock_content = mock_response["choices"][0]["message"]["content"]
        
        mock_pricing = {
            "input_tokens": 100,
            "output_tokens": 200,
            "model": model,
            "search_context_size": search_context_size,
            "input_token_cost": 0.0001,  # Mock cost for input tokens
            "output_token_cost": 0.0002,  # Mock cost for output tokens
            "total_token_cost": 0.0003,  # Mock total token cost
            "search_cost": 0.008,  # Mock cost for search
            "total_cost": 0.0083,  # Mock total cost
        }

        if include_sources:
            mock_citations = mock_response["citations"]
            return mock_content, mock_citations, mock_pricing
        else:
            return mock_content, mock_pricing

    logger.info("Querying Perplexity AI asynchronously")

    # Validate API key format
    if not api_key or not api_key.startswith("pplx-"):
        logger.error("Invalid Perplexity API key format. Keys should start with 'pplx-'")
        raise ValueError("Invalid Perplexity API key format. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using Perplexity API key: {masked_key}")

    # Initialize AsyncOpenAI client with Perplexity's base URL
    client = AsyncOpenAI(api_key=api_key, base_url="https://api.perplexity.ai")

    # Create messages for the API call
    messages = []
    
    # Only add system message if system_prompt is provided
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    # Add user message
    messages.append({"role": "user", "content": prompt})

    # Prepare additional parameters
    completion_params = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": messages,
        "web_search_options": {"search_context_size": search_context_size},
    }

    try:
        logger.debug("Sending async request to Perplexity API using AsyncOpenAI client...")

        response = await client.chat.completions.create(**completion_params)

        # Extract the content from the response
        content = response.choices[0].message.content

        # Calculate pricing
        pricing_info = _calculate_pricing(
            model=model,
            search_context_size=search_context_size,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens
        )

        # Check if citations are included in the response
        citations = getattr(response, "citations", None)

        # Return content, optional citations, and pricing
        if include_sources and citations:
            return content, citations, pricing_info
        else:
            return content, pricing_info

    except Exception as e:
        logger.error(f"Error in async Perplexity query: {str(e)}")
        error_message = str(e)

        if "401" in error_message:
            logger.error("Authentication failed (401). This usually means one of the following:")
            logger.error("1. Your API key has run out of credits - check your Perplexity dashboard")
            logger.error("2. Your API key has been invalidated or expired")
            logger.error("3. You need to register a payment method in your Perplexity account")
            raise ValueError("Perplexity API key authentication failed. Please check your account status and credits.")
        elif "429" in error_message:
            logger.error("Rate limit exceeded (429). You've made too many requests.")
            raise ValueError("Perplexity API rate limit exceeded.")

        raise


def _calculate_pricing(model: str, search_context_size: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
    """
    Calculate the pricing for a Perplexity API request.

    Args:
        model: The model used (e.g., "sonar", "sonar-pro")
        search_context_size: The search context size used ("low", "medium", "high")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        A dictionary containing pricing information
    """
    # Standardize model name for pricing lookup
    model_key = model.lower()
    if model_key != "sonar" and model_key != "sonar-pro":
        # Default to sonar if model not in pricing dictionary
        model_key = "sonar"
        logger.warning(f"Model {model} not found in pricing data, using 'sonar' for pricing calculation")

    # Standardize context size
    context_size = search_context_size.lower()
    if context_size not in ["low", "medium", "high"]:
        context_size = "medium"
        logger.warning(f"Context size {search_context_size} not found, using 'medium' for pricing calculation")

    # Get pricing rates
    input_rate = PRICING[model_key]["input_tokens_per_million"][context_size] / 1_000_000
    output_rate = PRICING[model_key]["output_tokens_per_million"][context_size] / 1_000_000
    request_rate = PRICING[model_key]["price_per_1000_requests"][context_size] / 1_000

    # Calculate costs
    input_token_cost = input_tokens * input_rate
    output_token_cost = output_tokens * output_rate
    total_token_cost = input_token_cost + output_token_cost
    search_cost = request_rate
    total_cost = total_token_cost + search_cost

    return {
        "model": model,
        "search_context_size": search_context_size,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_token_cost": round(input_token_cost, 6),
        "output_token_cost": round(output_token_cost, 6),
        "total_token_cost": round(total_token_cost, 6),
        "search_cost": round(search_cost, 6),
        "total_cost": round(total_cost, 6),
    }


def _get_default_mock_response(include_sources: bool = True) -> Dict[str, Any]:
    """
    Get a default mock response for Perplexity API.

    Args:
        include_sources: Whether to include sources in the response (default: True)

    Returns:
        A dictionary containing either just content or content and sources
    """
    # Base response with short, clear mock content
    response = {
        "choices": [
            {
                "message": {
                    "content": "# MOCK RESEARCH RESULTS\n\n"
                    "This is mock research content for SalesEQ.\n\n"
                    "- Person is a sales professional\n"
                    "- Company is in the tech industry\n"
                    "- They might be interested in sales analytics\n"
                    "- MOCK DATA: This research is not real\n"
                }
            }
        ]
    }

    if include_sources:
        response["citations"] = _get_default_mock_response_sources()["citations"]

    return response


def _get_default_mock_response_sources() -> Dict[str, Any]:
    """
    Get default mock sources with obviously fake URLs.

    Returns:
        A dictionary with mock sources
    """
    return {"citations": ["https://www.example.com/mock-profile-123", "https://www.mock-data.test/not-a-real-site"]}
