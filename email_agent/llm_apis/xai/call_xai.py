import json
import logging
from typing import Dict, Any, Optional, Type, Tuple, Union
from openai import OpenAI, AsyncOpenAI
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def _calculate_pricing(model: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
    """
    Calculate the pricing for an XAI API request.

    Args:
        model: The model used (e.g., "grok-3-mini", "grok-3")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        A dictionary containing pricing information
    """
    # Latest pricing model based on token usage (as of 2025)
    model_rates = {
        "grok-3-mini": {
            "input_rate": 0.30 / 1_000_000,  # $0.30 per million tokens
            "output_rate": 0.50 / 1_000_000,  # $0.50 per million tokens
        },
        "grok-3-mini-fast": {
            "input_rate": 0.60 / 1_000_000,  # $0.60 per million tokens
            "output_rate": 4.00 / 1_000_000,  # $4.00 per million tokens
        },
        "grok-3": {
            "input_rate": 3.00 / 1_000_000,  # $3.00 per million tokens
            "output_rate": 15.0 / 1_000_000,  # $15.00 per million tokens
        },
        "grok-3-fast": {
            "input_rate": 5.00 / 1_000_000,  # $5.00 per million tokens
            "output_rate": 25.0 / 1_000_000,  # $25.00 per million tokens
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
    total_cost = total_token_cost
    
    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_token_cost": round(input_token_cost, 6),
        "output_token_cost": round(output_token_cost, 6),
        "total_token_cost": round(total_token_cost, 6),
        "total_cost": round(total_cost, 6),
    }


def query_xai(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "grok-3-mini",
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to XAI's API and get the response.

    Args:
        prompt: The copy prompt to send to XAI.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "grok-3-mini")
        temperature: Optional temperature for model generation
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: XAI API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying XAI")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock XAI response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.000015,  # Mock cost for input tokens
            "output_token_cost": 0.00150,  # Mock cost for output tokens
            "total_token_cost": 0.00151,  # Mock total token cost
            "total_cost": 0.00151,  # Mock total cost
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
        logger.error("Invalid XAI API key")
        raise ValueError("Invalid XAI API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using XAI API key: {masked_key}")

    # Initialize OpenAI client with XAI base URL
    client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")

    logger.debug(f"Using model: {model}")

    # Log the request details
    logger.debug("==== REQUEST DETAILS ====")
    logger.debug(f"Model: {model}")
    if temperature is not None:
        logger.debug(f"Temperature: {temperature}")
    logger.debug(f"Max Output Tokens: {max_tokens}")
    logger.debug(f"Input: {prompt}")
    if system_prompt:
        logger.debug(f"System Prompt: {system_prompt}")
    logger.debug("========================")

    try:
        logger.debug("Sending request to XAI API...")

        response_content = None
        usage_info = None
        
        # Handle structured output
        if structured_output:
            # Prepare messages for structured output
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            # Call the API with the parse endpoint for structured output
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
            # Prepare messages for regular chat completion
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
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
                # Extract token counts
                input_tokens = getattr(usage_info, 'prompt_tokens', 0)
                output_tokens = getattr(usage_info, 'completion_tokens', 0)
                
                # Calculate pricing
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens
                )
            except Exception as e:
                logger.warning(f"Error calculating pricing: {str(e)}")
                # Fallback to estimation
                estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
                estimated_output_tokens = 100  # Default estimate for output
                
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=int(estimated_input_tokens),
                    output_tokens=int(estimated_output_tokens)
                )
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output
            
            pricing_info = _calculate_pricing(
                model=model,
                input_tokens=int(estimated_input_tokens),
                output_tokens=int(estimated_output_tokens)
            )
            
        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying XAI: {str(e)}")
        raise


async def query_xai_async(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "grok-3-mini",
    temperature: Optional[float] = None,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to XAI's API asynchronously and get the response.

    Args:
        prompt: The copy prompt to send to XAI.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "grok-3-mini")
        temperature: Optional temperature for model generation
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: XAI API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying XAI asynchronously")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock XAI response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.000015,  # Mock cost for input tokens
            "output_token_cost": 0.00150,  # Mock cost for output tokens
            "total_token_cost": 0.00151,  # Mock total token cost
            "total_cost": 0.00151,  # Mock total cost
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
        logger.error("Invalid XAI API key")
        raise ValueError("Invalid XAI API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using XAI API key: {masked_key}")

    # Initialize AsyncOpenAI client with XAI base URL
    client = AsyncOpenAI(api_key=api_key, base_url="https://api.x.ai/v1")

    logger.debug(f"Using model: {model}")

    # Log the request details
    logger.debug("==== REQUEST DETAILS ====")
    logger.debug(f"Model: {model}")
    if temperature is not None:
        logger.debug(f"Temperature: {temperature}")
    logger.debug(f"Max Output Tokens: {max_tokens}")
    logger.debug(f"Input: {prompt}")
    if system_prompt:
        logger.debug(f"System Prompt: {system_prompt}")
    logger.debug("========================")

    try:
        logger.debug("Sending async request to XAI API...")

        response_content = None
        usage_info = None
        
        # Handle structured output
        if structured_output:
            # Prepare messages for structured output
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            # Call the API with the parse endpoint for structured output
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
            # Prepare messages for regular chat completion
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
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
                # Extract token counts
                input_tokens = getattr(usage_info, 'prompt_tokens', 0)
                output_tokens = getattr(usage_info, 'completion_tokens', 0)
                
                # Calculate pricing
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens
                )
            except Exception as e:
                logger.warning(f"Error calculating pricing: {str(e)}")
                # Fallback to estimation
                estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
                estimated_output_tokens = 100  # Default estimate for output
                
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=int(estimated_input_tokens),
                    output_tokens=int(estimated_output_tokens)
                )
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output
            
            pricing_info = _calculate_pricing(
                model=model,
                input_tokens=int(estimated_input_tokens),
                output_tokens=int(estimated_output_tokens)
            )
            
        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying XAI asynchronously: {str(e)}")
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
    return ("Subject: SalesEQ: Enhance Your Sales Team's Emotional Intelligence\n\n"
            "Hi [First Name],\n\n"
            "I noticed your team at [Company] has been expanding your sales operations, and thought you might be interested in how we're helping companies like Kayesa improve their close rates by 30%.\n\n"
            "SalesEQ analyzes sales calls beyond just transcripts, measuring vocal inflection and emotional intelligence to give your team actionable insights.\n\n"
            "Would a quick 15-minute chat next week make sense to explore if this could help your team?\n\n"
            "Best,\n"
            "Trent Ballard\n"
            "Co-Founder & CTO, SalesEQ")
