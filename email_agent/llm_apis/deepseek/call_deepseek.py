import json
import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional, Type, Tuple, Union
from openai import OpenAI
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def _calculate_pricing(model: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
    """
    Calculate the pricing for a DeepSeek API request.

    Args:
        model: The model used (e.g., "deepseek-chat", "deepseek-reasoner")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        A dictionary containing pricing information
    """
    # Latest pricing model based on token usage (as of March 2025)
    model_rates = {
        "deepseek-chat": {
            "standard": {
                "input_rate_cache_hit": 0.07 / 1_000_000,  # $0.07 per million tokens 
                "input_rate_cache_miss": 0.27 / 1_000_000,  # $0.27 per million tokens
                "output_rate": 1.10 / 1_000_000,  # $1.10 per million tokens
            },
            "discount": {
                "input_rate_cache_hit": 0.035 / 1_000_000,  # $0.035 per million tokens (50% off)
                "input_rate_cache_miss": 0.135 / 1_000_000,  # $0.135 per million tokens (50% off)
                "output_rate": 0.550 / 1_000_000,  # $0.550 per million tokens (50% off)
            },
        },
        "deepseek-reasoner": {
            "standard": {
                "input_rate_cache_hit": 0.14 / 1_000_000,  # $0.14 per million tokens
                "input_rate_cache_miss": 0.55 / 1_000_000,  # $0.55 per million tokens
                "output_rate": 2.19 / 1_000_000,  # $2.19 per million tokens
            },
            "discount": {
                "input_rate_cache_hit": 0.035 / 1_000_000,  # $0.035 per million tokens (75% off)
                "input_rate_cache_miss": 0.135 / 1_000_000,  # $0.135 per million tokens (75% off)
                "output_rate": 0.550 / 1_000_000,  # $0.550 per million tokens (75% off)
            },
        },
    }
    
    # Check if model is supported for pricing calculation
    if model not in model_rates:
        logger.warning(f"Model {model} not found in pricing data. Cannot calculate pricing.")
        return None
    
    # Automatically determine if current time is in discount period (UTC 16:30-00:30)
    current_time_utc = datetime.now(timezone.utc)
    current_hour = current_time_utc.hour
    current_minute = current_time_utc.minute
    
    # Convert to 24-hour format decimal time for easier comparison
    current_time_decimal = current_hour + (current_minute / 60.0)
    
    # Discount period is UTC 16:30-00:30
    is_discount_time = (current_time_decimal >= 16.5) or (current_time_decimal < 0.5)
    
    rate_type = "discount" if is_discount_time else "standard"
    logger.debug(f"Using {rate_type} pricing (UTC time: {current_hour:02d}:{current_minute:02d})")
    
    # Get rates for the model based on time of day
    rates = model_rates[model][rate_type]
    
    # For simplicity, assume cache miss for input tokens
    input_token_cost = input_tokens * rates["input_rate_cache_miss"]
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
        "pricing_tier": rate_type
    }


def query_deepseek(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "deepseek-chat",
    temperature: Optional[float] = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to DeepSeek's API and get the response.

    Args:
        prompt: The copy prompt to send to DeepSeek.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "deepseek-chat")
        temperature: Optional temperature for model generation.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: DeepSeek API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying DeepSeek")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock DeepSeek response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000135,  # Mock cost for input tokens
            "output_token_cost": 0.000110,  # Mock cost for output tokens
            "total_token_cost": 0.0001235,  # Mock total token cost
            "total_cost": 0.0001235,  # Mock total cost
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
        logger.error("Invalid DeepSeek API key")
        raise ValueError("Invalid DeepSeek API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using DeepSeek API key: {masked_key}")

    # Initialize OpenAI client with DeepSeek base URL
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    logger.debug(f"Using model: {model}")

    # Log the request details
    logger.debug("==== REQUEST DETAILS ====")
    logger.debug(f"Model: {model}")
    if temperature is not None:
        logger.debug(f"Temperature: {temperature}")
    logger.debug(f"Max Output Tokens: {max_tokens}")
    logger.debug(f"User Prompt: {prompt}")
    if system_prompt:
        logger.debug(f"System Prompt: {system_prompt}")
    logger.debug("========================")

    try:
        logger.debug("Sending request to DeepSeek API...")
        
        # Prepare messages 
        messages = []
        
        # Only add system message if system_prompt is provided
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # Add user message
        messages.append({"role": "user", "content": prompt})
        
        # Set up parameters for the request
        params = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # Handle structured output if provided
        if structured_output:
            logger.debug(f"Using structured output with schema: {structured_output.__name__}")
            
            # Set response format to JSON object
            params["response_format"] = {"type": "json_object"}
            
            # DeepSeek requires the word "json" somewhere in the prompt when using json_object response format
            if "json" not in prompt.lower() and (system_prompt is None or "json" not in system_prompt.lower()):
                # If no system prompt, append to user prompt
                if not system_prompt:
                    messages[-1]["content"] = f"{prompt}\n\nPlease format your response as JSON."
                    logger.debug("Added JSON keyword to user prompt for DeepSeek API requirement")
                else:
                    # Append to system prompt
                    messages[0]["content"] = f"{system_prompt}\n\nPlease format your response as JSON."
                    logger.debug("Added JSON keyword to system prompt for DeepSeek API requirement")
            
            # Make the request
            response = client.chat.completions.create(**params)
            
            # Parse the response
            try:
                # Get the raw text response
                response_text = response.choices[0].message.content
                logger.debug(f"Raw structured response: {response_text}")
                
                # For structured output, the API should return valid JSON
                # Parse the JSON and convert to Pydantic model
                parsed_json = json.loads(response_text)
                response_content = structured_output.model_validate(parsed_json)
                logger.debug(f"Structured response parsed successfully")
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Return the response text if parsing fails
                response_content = response_text
        else:
            # Regular non-structured response
            response = client.chat.completions.create(**params)
            
            # Get the text response
            response_content = response.choices[0].message.content
        
        # Extract token counts from usage info
        usage_info = None
        if hasattr(response, 'usage'):
            usage_info = response.usage
        
        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info:
            try:
                # Get token counts from the usage object
                input_tokens = usage_info.prompt_tokens
                output_tokens = usage_info.completion_tokens
                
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
                
                # Try to calculate pricing with estimated tokens
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=int(estimated_input_tokens),
                    output_tokens=int(estimated_output_tokens)
                )
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output
            
            # Try to calculate pricing with estimated tokens
            pricing_info = _calculate_pricing(
                model=model,
                input_tokens=int(estimated_input_tokens),
                output_tokens=int(estimated_output_tokens)
            )
            
        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying DeepSeek: {str(e)}")
        raise


async def query_deepseek_async(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "deepseek-chat",
    temperature: Optional[float] = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to DeepSeek's API asynchronously and get the response.

    Args:
        prompt: The copy prompt to send to DeepSeek.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "deepseek-chat")
        temperature: Optional temperature for model generation.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: DeepSeek API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying DeepSeek asynchronously")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock DeepSeek response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000135,  # Mock cost for input tokens
            "output_token_cost": 0.000110,  # Mock cost for output tokens
            "total_token_cost": 0.0001235,  # Mock total token cost
            "total_cost": 0.0001235,  # Mock total cost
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
        logger.error("Invalid DeepSeek API key")
        raise ValueError("Invalid DeepSeek API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using DeepSeek API key: {masked_key}")

    # Initialize OpenAI async client with DeepSeek base URL
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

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
        logger.debug("Sending async request to DeepSeek API...")
        
        # Prepare messages 
        messages = []
        
        # Only add system message if system_prompt is provided
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # Add user message
        messages.append({"role": "user", "content": prompt})
        
        # Set up parameters for the request
        params = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # Handle structured output if provided
        if structured_output:
            logger.debug(f"Using structured output with schema: {structured_output.__name__}")
            
            # For structured output, we need to provide JSON schema instructions
            schema_json = structured_output.model_json_schema()
            schema_str = json.dumps(schema_json, indent=2)
            
            # Create a new system message with JSON schema instructions if needed
            if not system_prompt:
                json_instruction = (
                    "You are a world-class cold email copywriter.\n"
                    "Please output your response in the following JSON format:\n\n"
                    f"{schema_str}\n\n"
                    "Ensure your response is valid JSON and follows the structure exactly."
                )
                messages.insert(0, {"role": "system", "content": json_instruction})
            else:
                # If system_prompt is provided, append JSON instructions to user prompt
                json_instruction = (
                    "Please output your response in the following JSON format:\n\n"
                    f"{schema_str}\n\n"
                    "Ensure your response is valid JSON and follows the structure exactly."
                )
                # Update the user message with JSON format instructions
                messages[-1]["content"] = f"{prompt}\n\n{json_instruction}"
            
            # Set response format to JSON object
            params["response_format"] = {"type": "json_object"}
            
            # DeepSeek requires the word "json" somewhere in the prompt when using json_object response format
            if "json" not in prompt.lower() and (system_prompt is None or "json" not in system_prompt.lower()):
                # If no system prompt, append to user prompt
                if not system_prompt:
                    messages[-1]["content"] = f"{prompt}\n\nPlease format your response as JSON."
                    logger.debug("Added JSON keyword to user prompt for DeepSeek API requirement")
                else:
                    # Append to system prompt
                    messages[0]["content"] = f"{system_prompt}\n\nPlease format your response as JSON."
                    logger.debug("Added JSON keyword to system prompt for DeepSeek API requirement")
            
            # Make the request - note: there isn't a true async client
            # in the current OpenAI SDK for DeepSeek, so we use the synchronous client
            # for now. In a real production environment, you might want to create a wrapper
            # around this to make it truly async.
            response = client.chat.completions.create(**params)
            
            # Parse the response
            try:
                # Get the raw text response
                response_text = response.choices[0].message.content
                logger.debug(f"Raw structured response: {response_text}")
                
                # For structured output, the API should return valid JSON
                # Parse the JSON and convert to Pydantic model
                parsed_json = json.loads(response_text)
                response_content = structured_output.model_validate(parsed_json)
                logger.debug(f"Structured response parsed successfully")
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Return the response text if parsing fails
                response_content = response_text
        else:
            # Regular non-structured response
            response = client.chat.completions.create(**params)
            
            # Get the text response
            response_content = response.choices[0].message.content
        
        # Extract token counts from usage info
        usage_info = None
        if hasattr(response, 'usage'):
            usage_info = response.usage
        
        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info:
            try:
                # Get token counts from the usage object
                input_tokens = usage_info.prompt_tokens
                output_tokens = usage_info.completion_tokens
                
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
                
                # Try to calculate pricing with estimated tokens
                pricing_info = _calculate_pricing(
                    model=model,
                    input_tokens=int(estimated_input_tokens),
                    output_tokens=int(estimated_output_tokens)
                )
        else:
            # If usage info not available, estimate
            estimated_input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            estimated_output_tokens = 100  # Default estimate for output
            
            # Try to calculate pricing with estimated tokens
            pricing_info = _calculate_pricing(
                model=model,
                input_tokens=int(estimated_input_tokens),
                output_tokens=int(estimated_output_tokens)
            )
            
        # Always return content and pricing_info (which could be None)
        return (response_content, pricing_info)

    except Exception as e:
        logger.error(f"Error querying DeepSeek asynchronously: {str(e)}")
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
