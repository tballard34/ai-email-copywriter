import json
import logging
from typing import Dict, Any, Optional, Type, Tuple, Union
from google import genai
from google.genai import types
from pydantic import BaseModel

logger = logging.getLogger(__name__)


def _calculate_pricing(model: str, input_tokens: int, output_tokens: int) -> Dict[str, Any]:
    """
    Calculate the pricing for a Gemini API request.

    Args:
        model: The model used (e.g., "gemini-2.0-flash", "gemini-2.0-pro")
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        A dictionary containing pricing information
    """
    # Latest pricing model based on token usage (as of March 2025)
    model_rates = {
        "gemini-2.5-pro": {
            "input_rate": 1.25 / 1_000_000,  # $1.25 per million tokens
            "output_rate": 2.50 / 1_000_000,  # $2.50 per million tokens
        },
        "gemini-2.0-flash": {
            "input_rate": 0.10 / 1_000_000,  # $0.10 per million tokens
            "output_rate": 0.40 / 1_000_000,  # $0.40 per million tokens
        },
        "gemini-2.0-flash-lite": {
            "input_rate": 0.075 / 1_000_000,  # $0.075 per million tokens
            "output_rate": 0.30 / 1_000_000,  # $0.30 per million tokens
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
    total_cost = total_token_cost  # No additional costs for Gemini
    
    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_token_cost": round(input_token_cost, 6),
        "output_token_cost": round(output_token_cost, 6),
        "total_token_cost": round(total_token_cost, 6),
        "total_cost": round(total_cost, 6),
    }


def query_gemini(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "gemini-2.0-flash",
    temperature: Optional[float] = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to Gemini's API and get the response.

    Args:
        prompt: The copy prompt to send to Gemini.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "gemini-2.0-flash")
        temperature: Optional temperature for model generation.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Gemini API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying Gemini")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock Gemini response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000175,  # Mock cost for input tokens
            "output_token_cost": 0.000105,  # Mock cost for output tokens
            "total_token_cost": 0.0001225,  # Mock total token cost
            "total_cost": 0.0001225,  # Mock total cost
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
        logger.error("Invalid Gemini API key")
        raise ValueError("Invalid Gemini API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using Gemini API key: {masked_key}")

    # Initialize Gemini client
    client = genai.Client(api_key=api_key)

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
        logger.debug("Sending request to Gemini API...")
        
        # Prepare content based on whether system_prompt is provided
        if system_prompt:
            contents = [
                {"role": "system", "parts": [system_prompt]},
                {"role": "user", "parts": [prompt]}
            ]
            logger.debug("Using system prompt with user prompt in content")
        else:
            # If no system prompt, just use the user prompt as is
            contents = prompt
            logger.debug("Using only user prompt in content")
        
        # Handle structured output if provided
        if structured_output:
            logger.debug(f"Using structured output with schema: {structured_output.__name__}")
            
            config = types.GenerateContentConfig(
                max_output_tokens=max_tokens,
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=structured_output,
            )
            
            # Add system_instruction to config if provided
            if system_prompt:
                logger.debug(f"Using system_instruction: {system_prompt}")
                config.system_instruction = system_prompt
            
            # Generate content with structured output
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )
            
            # Parse the response
            try:
                # Get the raw text response
                response_text = response.text
                logger.debug(f"Raw structured response: {response_text}")
                
                # For structured output, the API should return valid JSON
                # Parse the JSON and convert to Pydantic model
                if hasattr(response, 'parsed'):
                    # If the response has a parsed attribute, use it directly
                    response_content = response.parsed
                    logger.debug("Used parsed attribute from response")
                else:
                    # Otherwise parse the JSON and validate against the model
                    parsed_json = json.loads(response_text)
                    response_content = structured_output.model_validate(parsed_json)
                    logger.debug("Manually parsed JSON response")
                
                logger.debug(f"Structured response parsed successfully")
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Return the response text if parsing fails
                response_content = response.text
        else:
            # Regular non-structured response
            config = types.GenerateContentConfig(
                max_output_tokens=max_tokens,
                temperature=temperature,
            )
            
            # Add system_instruction to config if provided
            if system_prompt:
                logger.debug(f"Using system_instruction: {system_prompt}")
                config.system_instruction = system_prompt
            
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )
            
            # Get the text response
            response_content = response.text
        
        # Extract token usage if available
        usage_info = None
        if hasattr(response, 'usage_metadata'):
            usage_info = response.usage_metadata
        
        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info and hasattr(usage_info, 'prompt_token_count') and hasattr(usage_info, 'candidates_token_count'):
            try:
                input_tokens = usage_info.prompt_token_count
                output_tokens = usage_info.candidates_token_count
                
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
        logger.error(f"Error querying Gemini: {str(e)}")
        raise


async def query_gemini_async(
    prompt: str, 
    mock_mode: bool = False, 
    model: str = "gemini-2.0-flash",
    temperature: Optional[float] = 0.7,
    max_tokens: int = 1000,
    api_key: Optional[str] = None,
    structured_output: Optional[Type[BaseModel]] = None,
    system_prompt: Optional[str] = None,
) -> Union[Dict[str, Any], BaseModel, str, Tuple[Union[BaseModel, str], Dict[str, Any]]]:
    """
    Send a prompt to Gemini's API asynchronously and get the response.

    Args:
        prompt: The copy prompt to send to Gemini.
        mock_mode: Whether to run in mock mode (default: False)
        model: The model name to use (default: "gemini-2.0-flash")
        temperature: Optional temperature for model generation.
        max_tokens: Maximum tokens to generate (default: 1000)
        api_key: Gemini API key
        structured_output: Optional Pydantic model class for structured output
        system_prompt: Optional system prompt to set context for the model (default: None)

    Returns:
        A tuple with (response, pricing_info) where pricing_info could be None if pricing 
        calculation is not available for the given model
    """
    logger.info("Querying Gemini asynchronously")

    # If in mock mode, return a fake response
    if mock_mode:
        logger.debug("MOCK MODE: Returning mock Gemini response")
        
        # Create mock pricing info
        mock_pricing = {
            "model": model,
            "input_tokens": 50,
            "output_tokens": 100,
            "input_token_cost": 0.0000175,  # Mock cost for input tokens
            "output_token_cost": 0.000105,  # Mock cost for output tokens
            "total_token_cost": 0.0001225,  # Mock total token cost
            "total_cost": 0.0001225,  # Mock total cost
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
        logger.error("Invalid Gemini API key")
        raise ValueError("Invalid Gemini API key. Please check your API key.")

    # Log the API key (partially masked) for debugging
    masked_key = api_key[:8] + "..." if api_key else "None"
    logger.debug(f"Using Gemini API key: {masked_key}")

    # Initialize Gemini client (using the same client for async)
    client = genai.Client(api_key=api_key)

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
        logger.debug("Sending async request to Gemini API...")
        
        # Just use the prompt directly - no OpenAI-style formatting
        contents = prompt
        logger.debug("Using prompt as content")
        
        # Handle structured output if provided
        if structured_output:
            logger.debug(f"Using structured output with schema: {structured_output.__name__}")
            
            config = types.GenerateContentConfig(
                max_output_tokens=max_tokens,
                temperature=temperature,
                response_mime_type="application/json",
                response_schema=structured_output,
            )
            
            # Add system_instruction to config if provided
            if system_prompt:
                logger.debug(f"Using system_instruction: {system_prompt}")
                config.system_instruction = system_prompt
            
            # Generate content with structured output
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )
            
            # Parse the response
            try:
                # Get the raw text response
                response_text = response.text
                logger.debug(f"Raw structured response: {response_text}")
                
                # For structured output, the API should return valid JSON
                # Parse the JSON and convert to Pydantic model
                if hasattr(response, 'parsed'):
                    # If the response has a parsed attribute, use it directly
                    response_content = response.parsed
                    logger.debug("Used parsed attribute from response")
                else:
                    # Otherwise parse the JSON and validate against the model
                    parsed_json = json.loads(response_text)
                    response_content = structured_output.model_validate(parsed_json)
                    logger.debug("Manually parsed JSON response")
                
                logger.debug(f"Structured response parsed successfully")
            except Exception as e:
                logger.error(f"Error parsing structured output: {str(e)}")
                # Return the response text if parsing fails
                response_content = response.text
        else:
            # Regular non-structured response
            config = types.GenerateContentConfig(
                max_output_tokens=max_tokens,
                temperature=temperature,
            )
            
            # Add system_instruction to config if provided
            if system_prompt:
                logger.debug(f"Using system_instruction: {system_prompt}")
                config.system_instruction = system_prompt
            
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )
            
            # Get the text response
            response_content = response.text
        
        # Extract token usage if available
        usage_info = None
        if hasattr(response, 'usage_metadata'):
            usage_info = response.usage_metadata
        
        # Calculate pricing based on usage info
        pricing_info = None
        if usage_info and hasattr(usage_info, 'prompt_token_count') and hasattr(usage_info, 'candidates_token_count'):
            try:
                input_tokens = usage_info.prompt_token_count
                output_tokens = usage_info.candidates_token_count
                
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
        logger.error(f"Error querying Gemini asynchronously: {str(e)}")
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
