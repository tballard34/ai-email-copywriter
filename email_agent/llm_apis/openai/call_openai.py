import json
import logging
from typing import Dict, Any, Optional, Type, Tuple, Union
from openai import OpenAI, AsyncOpenAI
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def _calculate_pricing(model: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
    """
    Calculate the pricing for an OpenAI API request.

    Args:
        model: The model used (e.g., "gpt-4o-mini", "gpt-4o")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        A dictionary containing pricing information
    """
    # Latest pricing model based on token usage (as of March 2025)
    model_rates = {
        "gpt-4o-mini": {
            "input_rate": 0.15 / 1_000_000,  # $0.15 per million tokens
            "output_rate": 0.60 / 1_000_000,  # $0.60 per million tokens
        },
        "gpt-4o": {
            "input_rate": 2.50 / 1_000_000,  # $2.50 per million tokens
            "output_rate": 10.0 / 1_000_000,  # $10.00 per million tokens
        },
        "gpt-4.5-preview": {
            "input_rate": 75.0 / 1_000_000,  # $75.00 per million tokens
            "output_rate": 150.0 / 1_000_000,  # $150.00 per million tokens
        },
        "o3-mini": {
            "input_rate": 1.10 / 1_000_000,  # $1.10 per million tokens
            "output_rate": 4.40 / 1_000_000,  # $4.40 per million tokens
        },
        "gpt-4.1-mini": {
            "input_rate": 0.40 / 1_000_000,  # $0.40 per million tokens
            "output_rate": 1.60 / 1_000_000,  # $1.60 per million tokens
        },
        "gpt-4.1": {
            "input_rate": 2.00 / 1_000_000,  # $2.00 per million tokens (from your documentation)
            "output_rate": 8.00 / 1_000_000,  # $8.60 per million tokens
        },
    }

    # Check if model is supported for pricing calculation
    if model not in model_rates:
        logger.warning(f"Model {model} not found in pricing data. Cannot calculate pricing.")
        return None

    # Get rates for the model
    rates = model_rates[model]

    # Calculate costs
    input_token_cost = input_tokens * rates["input_rate"]
    output_token_cost = output_tokens * rates["output_rate"]
    total_token_cost = input_token_cost + output_token_cost
    total_cost = total_token_cost  # No additional costs like search for OpenAI

    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_token_cost": round(input_token_cost, 6),
        "output_token_cost": round(output_token_cost, 6),
        "total_token_cost": round(total_token_cost, 6),
        "total_cost": round(total_cost, 6),
    }


def query_openai(
    user_prompt: str,
    mock_mode: bool = False,
    model: str = "o3-mini",
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to OpenAI's API and get the response.

    Args:
        user_prompt: The user prompt to send to OpenAI.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "o3-mini")
        temperature: Optional temperature for model generation. Not used for O3 models.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: OpenAI API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing
        calculation is not available for the given model
    """
    logger.info("Querying OpenAI")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock OpenAI response")

        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000075,  # Mock cost for input tokens
            "output_token_cost": 0.000060,  # Mock cost for output tokens
            "total_token_cost": 0.0000675,  # Mock total token cost
            "total_cost": 0.0000675,  # Mock total cost
        }

        if structured_output:
            mock_data = _generate_mock_structured_data(structured_output)
            return (mock_data, mock_pricing)
        else:
            # Return regular mock response text
            mock_text = _get_default_mock_response_text()
            return (mock_text, mock_pricing)

    # Validate API key format
    if not api_key:
        logger.error("Invalid OpenAI API key")
        raise ValueError("Invalid OpenAI API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using OpenAI API key: {masked_key}")

    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)

    logger.debug(f"Using model: {model}")

    # Log the request details
    logger.debug("==== REQUEST DETAILS ====")
    logger.debug(f"Model: {model}")
    if temperature is not None and not model.startswith("o3"):
        logger.debug(f"Temperature: {temperature}")
    logger.debug(f"Max Output Tokens: {max_tokens}")
    logger.debug(f"User Prompt: {user_prompt}")
    if system_prompt:
        logger.debug(f"System Prompt: {system_prompt}")
    logger.debug("========================")

    try:
        logger.debug("Sending request to OpenAI API...")

        response_content = None
        usage_info = None

        # Use traditional chat.completions.create for all models
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        # Handle structured output
        if structured_output:
            response = client.beta.chat.completions.parse(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature if temperature is not None else 0.7,
                response_format=structured_output,
            )
            
            # Extract structured data
            try:
                parsed_data = response.choices[0].message.parsed
                logger.debug(f"Structured response parsed successfully")
                response_content = parsed_data
                
                # Extract usage information if available
                if hasattr(response, 'usage'):
                    usage_info = response.usage
                    
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Try to extract text content as fallback
                try:
                    response_content = response.choices[0].message.content
                except:
                    response_content = str(response)
        else:
            # Regular chat completion for all models
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature if temperature is not None else 0.7,
            )
            
            # Extract text response
            response_content = response.choices[0].message.content
            logger.debug(f"Response received successfully")
            
            # Extract usage information if available
            if hasattr(response, 'usage'):
                usage_info = response.usage

        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info:
            try:
                # Check for the format of usage_info and extract token counts
                # Handle different response structures from the API
                input_tokens = 0
                output_tokens = 0

                # Try different attribute names based on API response format
                if hasattr(usage_info, "prompt_tokens") and hasattr(usage_info, "completion_tokens"):
                    # Original format
                    input_tokens = usage_info.prompt_tokens
                    output_tokens = usage_info.completion_tokens
                elif hasattr(usage_info, "input_tokens") and hasattr(usage_info, "output_tokens"):
                    # Alternative format
                    input_tokens = usage_info.input_tokens
                    output_tokens = usage_info.output_tokens
                elif hasattr(usage_info, "total_tokens"):
                    # If only total is available, estimate a 30/70 split
                    total = usage_info.total_tokens
                    input_tokens = int(total * 0.3)  # Estimate input as 30% of total
                    output_tokens = int(total * 0.7)  # Estimate output as 70% of total
                else:
                    # Log the actual structure for debugging
                    logger.warning(f"Unknown usage info structure: {dir(usage_info)}")
                    # Fallback to estimation based on prompt length
                    estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
                    estimated_output_tokens = 100  # Default estimate for output
                    input_tokens = int(estimated_input_tokens)
                    output_tokens = int(estimated_output_tokens)

                # Calculate pricing with the extracted token counts
                pricing_info = _calculate_pricing(model=model, input_tokens=input_tokens, output_tokens=output_tokens)
            except Exception as e:
                logger.warning(f"Error calculating pricing: {str(e)}")
                # Fallback to estimation
                estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
                estimated_output_tokens = 100  # Default estimate for output

                # Try to calculate pricing with estimated tokens
                pricing_info = _calculate_pricing(model=model, input_tokens=int(estimated_input_tokens), output_tokens=int(estimated_output_tokens))
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output

            # Try to calculate pricing with estimated tokens
            pricing_info = _calculate_pricing(model=model, input_tokens=int(estimated_input_tokens), output_tokens=int(estimated_output_tokens))

        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying OpenAI: {str(e)}")
        raise


async def query_openai_async(
    user_prompt: str,
    mock_mode: bool = False,
    model: str = "o3-mini",
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to OpenAI's API asynchronously and get the response.

    Args:
        user_prompt: The user prompt to send to OpenAI.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "o3-mini")
        temperature: Optional temperature for model generation. Not used for O3 models.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: OpenAI API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing
        calculation is not available for the given model
    """
    logger.info("Querying OpenAI asynchronously")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock OpenAI response")

        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000075,  # Mock cost for input tokens
            "output_token_cost": 0.000060,  # Mock cost for output tokens
            "total_token_cost": 0.0000675,  # Mock total token cost
            "total_cost": 0.0000675,  # Mock total cost
        }

        if structured_output:
            mock_data = _generate_mock_structured_data(structured_output)
            return (mock_data, mock_pricing)
        else:
            # Return regular mock response text
            mock_text = _get_default_mock_response_text()
            return (mock_text, mock_pricing)

    # Validate API key format
    if not api_key:
        logger.error("Invalid OpenAI API key")
        raise ValueError("Invalid OpenAI API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using OpenAI API key: {masked_key}")

    # Initialize AsyncOpenAI client
    client = AsyncOpenAI(api_key=api_key)

    logger.debug(f"Using model: {model}")

    # Log the request details
    logger.debug("==== REQUEST DETAILS ====")
    logger.debug(f"Model: {model}")
    if temperature is not None and not model.startswith("o3"):
        logger.debug(f"Temperature: {temperature}")
    logger.debug(f"Max Output Tokens: {max_tokens}")
    logger.debug(f"User Prompt: {user_prompt}")
    if system_prompt:
        logger.debug(f"System Prompt: {system_prompt}")
    logger.debug("========================")

    try:
        logger.debug("Sending async request to OpenAI API...")

        response_content = None
        usage_info = None

        # Use traditional chat.completions.create for all models
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        # Handle structured output
        if structured_output:
            response = await client.beta.chat.completions.parse(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature if temperature is not None else 0.7,
                response_format=structured_output,
            )
            
            # Extract structured data
            try:
                parsed_data = response.choices[0].message.parsed
                logger.debug(f"Structured response parsed successfully")
                response_content = parsed_data
                
                # Extract usage information if available
                if hasattr(response, 'usage'):
                    usage_info = response.usage
                    
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Try to extract text content as fallback
                try:
                    response_content = response.choices[0].message.content
                except:
                    response_content = str(response)
        else:
            # Regular chat completion for all models
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature if temperature is not None else 0.7,
            )
            
            # Extract text response
            response_content = response.choices[0].message.content
            logger.debug(f"Response received successfully")
            
            # Extract usage information if available
            if hasattr(response, 'usage'):
                usage_info = response.usage

        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info:
            try:
                # Check for the format of usage_info and extract token counts
                # Handle different response structures from the API
                input_tokens = 0
                output_tokens = 0

                # Try different attribute names based on API response format
                if hasattr(usage_info, "prompt_tokens") and hasattr(usage_info, "completion_tokens"):
                    # Original format
                    input_tokens = usage_info.prompt_tokens
                    output_tokens = usage_info.completion_tokens
                elif hasattr(usage_info, "input_tokens") and hasattr(usage_info, "output_tokens"):
                    # Alternative format
                    input_tokens = usage_info.input_tokens
                    output_tokens = usage_info.output_tokens
                elif hasattr(usage_info, "total_tokens"):
                    # If only total is available, estimate a 30/70 split
                    total = usage_info.total_tokens
                    input_tokens = int(total * 0.3)  # Estimate input as 30% of total
                    output_tokens = int(total * 0.7)  # Estimate output as 70% of total
                else:
                    # Log the actual structure for debugging
                    logger.warning(f"Unknown usage info structure: {dir(usage_info)}")
                    # Fallback to estimation based on prompt length
                    estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
                    estimated_output_tokens = 100  # Default estimate for output
                    input_tokens = int(estimated_input_tokens)
                    output_tokens = int(estimated_output_tokens)

                # Calculate pricing with the extracted token counts
                pricing_info = _calculate_pricing(model=model, input_tokens=input_tokens, output_tokens=output_tokens)
            except Exception as e:
                logger.warning(f"Error calculating pricing: {str(e)}")
                # Fallback to estimation
                estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
                estimated_output_tokens = 100  # Default estimate for output

                # Try to calculate pricing with estimated tokens
                pricing_info = _calculate_pricing(model=model, input_tokens=int(estimated_input_tokens), output_tokens=int(estimated_output_tokens))
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(user_prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output

            # Try to calculate pricing with estimated tokens
            pricing_info = _calculate_pricing(model=model, input_tokens=int(estimated_input_tokens), output_tokens=int(estimated_output_tokens))

        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying OpenAI asynchronously: {str(e)}")
        raise


def _generate_mock_structured_data(structured_output: Type[BaseModel]) -> BaseModel:
    """
    Generate mock data based on a Pydantic model.

    Args:
        structured_output: Pydantic model class

    Returns:
        An instance of the provided Pydantic model with mock data
    """
    logger.debug(f"Generating mock data for {structured_output.__name__}")

    # Get model fields and their types
    fields = structured_output.model_fields
    mock_data = {}

    # Generate mock data based on field types
    for field_name, field_info in fields.items():
        # Get the field type
        field_type = field_info.annotation

        if hasattr(field_type, "model_fields") and getattr(field_type, "model_fields", None):
            # This is a nested Pydantic model
            logger.debug(f"Creating nested mock data for field {field_name} with type {field_type}")
            # Recursively generate mock data for nested model
            mock_data[field_name] = _generate_mock_structured_data(field_type)
        else:
            # For simple fields, use a default mock value
            description = getattr(field_info, "description", field_name)
            if field_type == str:
                mock_data[field_name] = f"Mock {description}"
            elif field_type == int:
                mock_data[field_name] = 42
            elif field_type == float:
                mock_data[field_name] = 4.2
            elif field_type == bool:
                mock_data[field_name] = True
            else:
                # For any other type, use string
                mock_data[field_name] = f"Mock {description}"

    # Validate the mock data against the model
    try:
        logger.debug(f"Mock data for {structured_output.__name__}: {json.dumps(mock_data, default=str)}")
        validated_mock = structured_output.model_validate(mock_data)
        logger.debug(f"Created mock structured data for {structured_output.__name__}")
        return validated_mock
    except Exception as e:
        logger.error(f"Error creating mock structured data for {structured_output.__name__}: {e}")
        # Fall back to creating an empty instance if validation fails
        try:
            # Create minimal data that will pass validation
            empty_data = {}
            for field_name, field_info in fields.items():
                if field_info.is_required():
                    field_type = field_info.annotation
                    if hasattr(field_type, "model_fields"):
                        empty_data[field_name] = _generate_mock_structured_data(field_type)
                    else:
                        empty_data[field_name] = "Mock value"

            return structured_output.model_validate(empty_data)
        except Exception as e2:
            logger.error(f"Failed to create fallback mock data: {e2}")
            # Last resort - use model_construct directly
            return structured_output.model_construct()


def _get_default_mock_response_text() -> str:
    """
    Get the default mock response text.

    Returns:
        A string with the default mock email response
    """
    return (
        "Subject: SalesEQ: Enhance Your Sales Team's Emotional Intelligence\n\n"
        "Hi [First Name],\n\n"
        "I noticed your team at [Company] has been expanding your sales operations, and thought you might be interested in how we're helping companies like Kayesa improve their close rates by 30%.\n\n"
        "SalesEQ analyzes sales calls beyond just transcripts, measuring vocal inflection and emotional intelligence to give your team actionable insights.\n\n"
        "Would a quick 15-minute chat next week make sense to explore if this could help your team?\n\n"
        "Best,\n"
        "Trent Ballard\n"
        "Co-Founder & CTO, SalesEQ"
    )
