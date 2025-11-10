"""
Email Copy Agent

This module handles generating email copy based on research results using OpenAI's GPT4o model
"""

import csv
import json
import logging
import importlib.util
import sys
import asyncio
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime
from pathlib import Path
from email_agent.llm_apis.call_llm import query_llm, query_llm_async
from email_agent.base_step import BaseStep

from pydantic import BaseModel

from email_agent.utils.template_utils import process_template


class EmailCopyAgent(BaseStep):
    """
    Agent responsible for generating email copy based on research results using OpenAI.
    
    Features:
    - Generates structured email copy based on prompts and research results
    - Supports multiple emails in a sequence through column prefixing
    - Requires the 'csv_column_prefix' variable in each prompt file (e.g., "email1", "email2")
    - Generates column names like copy_<prefix>_response_subject for structured fields
    - Creates a separate output folder for each run
    """

    def __init__(self, config_dict: Dict[str, Any]):
        """
        Initialize the email copy agent.

        Args:
            config_dict: Configuration dictionary
        """
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing Email Copy Agent")
        
        # Log the config
        self.logger.debug(f"config_dict: {config_dict}")

        # Store the config
        self.config = config_dict
        
        # Log mode using dictionary access
        if self.config["mode"]["live_mode"]:
            self.logger.info("Running in LIVE MODE - API calls will be made")
        else:
            self.logger.info("Running in MOCK MODE - no actual API calls will be made")
        
        # Get the template path from config using dictionary access
        self.prompt_template_path = self.config["paths"]["copy"]["prompt"]
        self.logger.info(f"Using copy prompt template: {self.prompt_template_path}")

        # Load the StructuredEmail class dynamically from the prompt file
        try:
            # Get the absolute path to the prompt file
            prompt_path = Path(self.prompt_template_path).resolve()
            
            # Create a module spec from the file path
            spec = importlib.util.spec_from_file_location("prompt_module", prompt_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Could not load module from {prompt_path}")
                
            # Create a new module based on the spec
            module = importlib.util.module_from_spec(spec)
            sys.modules["prompt_module"] = module
            
            # Execute the module
            spec.loader.exec_module(module)
            
            # Get the StructuredEmail class from the module
            self.StructuredEmail = getattr(module, "StructuredEmail")
            
            # Get the csv_column_prefix if available, default to empty string
            self.csv_column_prefix = getattr(module, "csv_column_prefix", "")
            if self.csv_column_prefix:
                self.logger.debug(f"Using CSV column prefix: {self.csv_column_prefix}")
            else:
                self.logger.debug("No CSV column prefix specified, using default column names")
            
            # Load system_prompt if available
            self.system_prompt = getattr(module, "system_prompt", None)
            if self.system_prompt:
                self.logger.debug(f"Using system prompt from template file: {self.system_prompt[:50]}...")
            else:
                self.logger.debug("No system prompt defined in template file, using default instructions")
            
            self.logger.debug(f"Successfully loaded StructuredEmail from {prompt_path}")
        except Exception as e:
            self.logger.error(f"Failed to load from prompt file: {str(e)}")
            raise

        # Create output directory
        self.output_dir = Path(self.config["paths"]["copy"]["output"])
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Using output directory: {self.output_dir}")
        self.logger.info("Email Copy Agent initialized successfully")

    def load_research_results(self, csv_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Load research results from a CSV file.

        Args:
            csv_path: Optional path to the CSV file. Uses the default from settings if not provided.

        Returns:
            List of dictionaries containing the CSV data.
        """
        # 1. If CSV path is passed, use it directly
        if csv_path:
            self.logger.debug(f"Using provided CSV path: {csv_path}")
            return self._load_csv_file(csv_path)
        
        # 2. Get path from config
        input_path = self.config["paths"]["copy"]["input"]
        self.logger.debug(f"Input path from config: {input_path}")
        
        # Handle Jinja template patterns if present
        if "{{" in input_path and "}}" in input_path:
            self.logger.error(f"Input path contains unprocessed Jinja template: {input_path}")
            if "_meta" in self.config.get("defaults", {}) and "template_timestamp" in self.config["defaults"]["_meta"]:
                timestamp = self.config["defaults"]["_meta"]["template_timestamp"]
                input_path = input_path.replace("{{ now|datetime('%Y-%m-%d_%H-%M-%S') }}", timestamp)
                self.logger.info(f"Corrected path using timestamp: {input_path}")
            else:
                raise ValueError(f"Input path contains unprocessed Jinja template and no timestamp in metadata")
        
        # 3. Handle different path formats
        path = Path(input_path)
        
        # Case: path/to/dir/* pattern
        if input_path.endswith("/*"):
            path = Path(input_path[:-2])  # Remove /* suffix
            
            if not path.exists():
                raise FileNotFoundError(f"Directory not found: {path}")
                
            # Look for run_* directories
            run_dirs = sorted(
                [d for d in path.glob("run_*") if d.is_dir()],
                key=lambda d: d.stat().st_mtime,
                reverse=True
            )
            
            if run_dirs:
                # Look for output.csv in the most recent run directory
                latest_dir = run_dirs[0]
                output_csv = latest_dir / "output.csv"
                
                if output_csv.exists():
                    self.logger.info(f"Using output.csv from latest run directory: {latest_dir}")
                    return self._load_csv_file(output_csv)
                
                # Fallback to any CSV in the directory
                csv_files = list(latest_dir.glob("*.csv"))
                if csv_files:
                    newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                    self.logger.info(f"Using most recent CSV file {newest_csv.name} from: {latest_dir}")
                    return self._load_csv_file(newest_csv)
                    
            # If no run directories or no CSVs in latest run dir, check for CSVs directly in the base dir
            csv_files = list(path.glob("*.csv"))
            if csv_files:
                newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                self.logger.info(f"Using most recent CSV file in base directory: {newest_csv}")
                return self._load_csv_file(newest_csv)
                
            raise FileNotFoundError(f"No CSV files found in {path} or its run_* subdirectories")
        
        # Case: path ends with output.csv explicitly
        elif input_path.endswith("output.csv"):
            if not path.exists():
                raise FileNotFoundError(f"CSV file not found: {path}")
            self.logger.info(f"Using explicitly specified output.csv: {path}")
            return self._load_csv_file(path)
            
        # Case: path is a directory
        elif path.is_dir():
            output_csv = path / "output.csv"
            if output_csv.exists():
                self.logger.info(f"Using output.csv from directory: {path}")
                return self._load_csv_file(output_csv)
                
            # Fallback to any CSV
            csv_files = list(path.glob("*.csv"))
            if csv_files:
                newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                self.logger.info(f"Using most recent CSV file in directory: {newest_csv}")
                return self._load_csv_file(newest_csv)
                
            raise FileNotFoundError(f"No CSV files found in directory: {path}")
            
        # Case: path is a direct file path
        else:
            if not path.exists():
                raise FileNotFoundError(f"CSV file not found: {path}")
            self.logger.info(f"Using specified CSV file path: {path}")
            return self._load_csv_file(path)

    def _load_csv_file(self, csv_path: Union[str, Path]) -> List[Dict[str, Any]]:
        """
        Load data from a CSV file.
        
        Args:
            csv_path: Path to the CSV file
            
        Returns:
            List of dictionaries containing the CSV data
            
        Raises:
            Exception: If there's an error loading the CSV file
        """
        try:
            with open(csv_path, "r", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                data = [row for row in reader]
                self.logger.info(f"Successfully loaded {len(data)} rows from CSV file")
                return data
        except Exception as e:
            self.logger.error(f"Error loading CSV data from {csv_path}: {str(e)}")
            raise

    def get_contact_batch(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Get a batch of contacts based on start_row_copy and end_row_copy settings.

        Args:
            contacts: List of contact dictionaries from the CSV.

        Returns:
            List of contacts within the specified row range.
        """
        # Get row range from config
        start_row = self.config["processing"]["start_row"]
        end_row = self.config["processing"]["end_row"]

        # Validate row range
        if start_row < 0:
            self.logger.warning(f"Invalid start_row_copy {start_row}, using 0")
            start_row = 0
        if end_row < start_row:
            self.logger.warning(f"Invalid end_row_copy {end_row}, using {start_row + 1}")
            end_row = start_row + 1
        if end_row > len(contacts):
            self.logger.warning(f"end_row_copy {end_row} exceeds number of contacts {len(contacts)}, using {len(contacts)}")
            end_row = len(contacts)

        # Get contacts within range
        batch = contacts[start_row:end_row]
        self.logger.info(f"Processing contacts from row {start_row} to {end_row} (total: {len(batch)})")
        return batch

    def query_llm(self, prompt: str, structured_output: Optional[BaseModel] = None) -> Tuple[Any, Optional[Dict[str, Any]]]:
        """
        Query the LLM with the given prompt.
        
        This is a wrapper around the query_llm function from llm_apis.call_llm.
        
        Args:
            prompt: The prompt to send to the LLM
            structured_output: Optional Pydantic model for structured output
            
        Returns:
            A tuple of (content, pricing_info) where pricing_info may be None if unavailable
        """
        # Get the model provider and model name from the config
        model_provider = self.config["llm"]["model_provider"]
        model = self.config["llm"]["model"]
        
        # API key handling is now managed by call_llm.py
        return query_llm(
            user_prompt=prompt,
            model_provider=model_provider,
            model=model,
            config_dict=self.config,  # Pass the entire config object
            mock_mode=not self.config["mode"]["live_mode"],
            temperature=self.config["llm"]["temperature"],
            max_tokens=self.config["llm"]["max_tokens"],
            structured_output=structured_output,
            system_prompt=self.system_prompt
        )

    async def query_llm_async(self, prompt: str, structured_output: Optional[BaseModel] = None) -> Tuple[Any, Optional[Dict[str, Any]]]:
        """
        Query the LLM with the given prompt asynchronously.
        
        This is a wrapper around the query_llm_async function from llm_apis.call_llm.
        
        Args:
            prompt: The prompt to send to the LLM
            structured_output: Optional Pydantic model for structured output
            
        Returns:
            A tuple of (content, pricing_info) where pricing_info may be None if unavailable
        """
        # Get the model provider and model name from the config
        model_provider = self.config["llm"]["model_provider"]
        model = self.config["llm"]["model"]
        
        # API key handling is now managed by call_llm.py
        return await query_llm_async(
            user_prompt=prompt,
            model_provider=model_provider,
            model=model,
            config_dict=self.config,  # Pass the entire config object
            mock_mode=not self.config["mode"]["live_mode"],
            temperature=self.config["llm"]["temperature"],
            max_tokens=self.config["llm"]["max_tokens"],
            structured_output=structured_output,
            system_prompt=self.system_prompt
        )

    def display_pricing(self, pricing_info: Optional[Dict[str, Any]]) -> str:
        """
        Format pricing information for display in Markdown.

        Args:
            pricing_info: Dictionary containing pricing information or None if unavailable

        Returns:
            Formatted markdown string with pricing details
        """
        if not pricing_info:
            return "No pricing information available for this model."
        
        # Convert pricing info to cents for more readable display
        pricing_cents = {
            "input_token_cost": pricing_info.get("input_token_cost", 0) * 100,
            "output_token_cost": pricing_info.get("output_token_cost", 0) * 100,
            "total_token_cost": pricing_info.get("total_token_cost", 0) * 100,
            "total_cost": pricing_info.get("total_cost", 0) * 100
        }
        
        # Create readable display of pricing
        pricing_display = f"""## LLM API Usage
**Model:** {pricing_info.get("model", "unknown")}
**Input Tokens:** {pricing_info.get("input_tokens", 0)}
**Output Tokens:** {pricing_info.get("output_tokens", 0)}
**Input Token Cost:** {pricing_cents["input_token_cost"]:.2f}¢
**Output Token Cost:** {pricing_cents["output_token_cost"]:.2f}¢
**Total Token Cost:** {pricing_cents["total_token_cost"]:.2f}¢
**Total Cost:** {pricing_cents["total_cost"]:.2f}¢
"""
        return pricing_display

    def generate_email_for_contact(self, csv_with_research: Dict[str, Any], use_structured_output: bool = True) -> Dict[str, Any]:
        """
        Generate email copy for a single contact based on their research results.

        Args:
            research_result: A dictionary containing research result information.
            use_structured_output: Whether to use structured output format

        Returns:
            A dictionary containing the email copy and file paths.
        """
        self.logger.info(f"Generating email for: {csv_with_research}")
        self.logger.info(csv_with_research)
        self.logger.info("hello")
        person_first_name = csv_with_research.get("person_first_name", "")
        person_last_name = csv_with_research.get("person_last_name", "")
        
        self.logger.info(f"Generating email for: {person_first_name} {person_last_name}")

        # Create a folder for this contact - using first and last name
        if person_first_name and person_last_name:
            folder_name = f"{person_first_name}_{person_last_name}".lower().replace(" ", "_")
        elif person_first_name:
            folder_name = person_first_name.lower().replace(" ", "_")
        elif person_last_name:
            folder_name = person_last_name.lower().replace(" ", "_")
        else:
            folder_name = "unknown"

        contacts_dir = self.output_dir / "contacts"
        contacts_dir.mkdir(exist_ok=True)
        contact_dir = contacts_dir / folder_name
        contact_dir.mkdir(exist_ok=True)

        self.logger.debug(f"Created contact directory: {contact_dir}")

        # Use research_content directly from the CSV data
        # The research_content column should already contain the research content
        # This avoids loading from the file which includes metadata not needed for the prompt
        
        # Generate the copy prompt using template - pass the entire dictionary
        try:
            copy_prompt = process_template(
                template_path=self.prompt_template_path,
                params=csv_with_research
            )
        except ValueError as e:
            self.logger.error(f"Template error for {person_first_name} {person_last_name}: {str(e)}")
            raise

        # Save the prompt to a file
        prompt_file = contact_dir / "copy_prompt.md"
        with open(prompt_file, "w", encoding="utf-8") as file:
            display_name = f"{person_first_name} {person_last_name}".strip()
            if not display_name:
                display_name = "Unknown"
            file.write(f"# Email Copy Prompt for: {display_name}\n\n")
            file.write(f"## Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            file.write(f"## Prompt Content\n\n")
            file.write(copy_prompt)  # Write the prompt directly without code block formatting

        self.logger.debug(f"Saved copy prompt to: {prompt_file}")
        
        # Query OpenAI
        pricing_info = None
        if use_structured_output:
            structured_email, pricing_info = self.query_llm(copy_prompt, structured_output=self.StructuredEmail)

            # Save structured output to JSON file
            structured_file = contact_dir / "email_structured.json"
            
            # Check if we got a StructuredEmail instance or fallback to string
            if isinstance(structured_email, self.StructuredEmail):
                with open(structured_file, "w", encoding="utf-8") as file:
                    json.dump(structured_email.model_dump(), file, indent=2)
                self.logger.debug(f"Saved structured email to: {structured_file}")
                
                # Format the email content from structured output
                email_content = self._format_structured_email(structured_email.model_dump(), csv_with_research)
            else:
                # Handle case where we got a string instead of a structured output
                self.logger.warning(f"Did not receive structured output, got {type(structured_email)} instead")
                # Create a simple structure with the content
                simple_structure = {
                    "content": structured_email if isinstance(structured_email, str) else str(structured_email)
                }
                with open(structured_file, "w", encoding="utf-8") as file:
                    json.dump(simple_structure, file, indent=2)
                email_content = self._format_structured_email(simple_structure, csv_with_research)
        else:
            # Traditional approach without structured output - returns raw text
            raw_content, pricing_info = self.query_llm(copy_prompt)
            # Create a simple structure with the content
            simple_structure = {
                "content": raw_content
            }
            email_content = self._format_structured_email(simple_structure, csv_with_research)

        # Save response to MD file
        email_file = contact_dir / "response.md"
        with open(email_file, "w", encoding="utf-8") as file:
            display_name = f"{person_first_name} {person_last_name}".strip()
            if not display_name:
                display_name = "Unknown"
            file.write(f"# Email for: {display_name}\n\n")
            
            # Write the structured JSON at the top instead of formatted email
            file.write(f"## JSON Response\n\n")
            file.write("```json\n")
            
            # Determine the JSON content to write based on what we have
            if use_structured_output and isinstance(structured_email, self.StructuredEmail):
                # If we have a proper structured output model
                json_content = json.dumps(structured_email.model_dump(), indent=2)
            elif 'structured_file' in locals():
                # If we have already created a structured file, read from it
                try:
                    with open(structured_file, "r", encoding="utf-8") as f:
                        structured_data = json.load(f)
                        json_content = json.dumps(structured_data, indent=2)
                except Exception:
                    # Fallback to simple structure if file can't be read
                    json_content = json.dumps(simple_structure, indent=2)
            else:
                # Fallback to simple structure
                json_content = json.dumps(simple_structure, indent=2)
                
            file.write(json_content)
            file.write("\n```\n\n")
            
            # Add pricing information if available
            if pricing_info:
                file.write(self.display_pricing(pricing_info))
                file.write("\n")
            
            # Now write all CSV columns with proper newline encoding at the bottom
            file.write("## Contact Data\n\n")
            
            max_chars = 40  # Maximum characters before truncation
            
            for key, value in csv_with_research.items():
                # Convert to string 
                str_value = str(value) if value is not None else ""
                
                # Handle all values consistently:
                # 1. Replace actual newlines with literal "\n" for display
                display_value = str_value.replace("\n", "\\n")
                
                # 2. Truncate if still too long
                if len(display_value) > max_chars:
                    display_value = display_value[:max_chars] + "..."
                
                # 3. Write field with consistent formatting
                file.write(f"- **{key}**: {display_value}\n")

        self.logger.debug(f"Saved response to: {email_file}")

        # Save to output CSV
        result = self.save_to_output_csv(
            contact=csv_with_research,
            email_content=email_content,
            output_dir=str(contact_dir),
            prompt_file=str(prompt_file),
            email_file=str(email_file),
            structured_file=str(structured_file),
            copy_pricing_info=pricing_info
        )

        return result

    def _format_structured_email(self, structured_email: dict, csv_with_research: Dict[str, Any]) -> str:
        """
        Format an email simply with greeting, content, and signature.

        Args:
            structured_email: The email data from any structure
            csv_with_research: The original CSV data with contact info

        Returns:
            Formatted email as plain text
        """
        email_parts = []
        
        # 1. Add greeting with first name from CSV
        person_first_name = csv_with_research.get("person_first_name", "")
        email_parts.append(f"Hey {person_first_name}")
        email_parts.append("")  # Empty line after greeting
        
        # 2. Extract content, handling different possible formats
        if "content" in structured_email:
            # Simple content field (used for non-structured responses)
            content = structured_email["content"]
            if isinstance(content, str):
                # Split by newlines to get paragraphs
                for paragraph in content.split('\n'):
                    if paragraph.strip():
                        email_parts.append(paragraph.strip())
                        email_parts.append("")
        else:
            # For structured output, try to extract content fields
            # Convert nested structure to flat paragraphs
            content_fields = []
            
            # Common fields in our structured output
            for section in ["intro", "body", "call_to_action"]:
                if section in structured_email:
                    section_data = structured_email[section]
                    if isinstance(section_data, dict):
                        # Add all text values from this section
                        for value in section_data.values():
                            if isinstance(value, str) and value.strip():
                                content_fields.append(value.strip())
                    elif isinstance(section_data, str) and section_data.strip():
                        content_fields.append(section_data.strip())
            
            # Add all found content with spacing
            for paragraph in content_fields:
                email_parts.append(paragraph)
                email_parts.append("")
        
        # 3. Add signature
        email_parts.append("Best,")
        email_parts.append("Trent Ballard")
        email_parts.append("Founder @ SalesEQ")
        
        # Remove trailing empty line if present
        while email_parts and not email_parts[-1].strip():
            email_parts.pop()
        
        return "\n".join(email_parts)

    def process_contacts(self, use_structured_output: bool = True) -> List[Dict[str, Any]]:
        """
        Process the research results and generate email copy for each contact.
        Will run in parallel mode if run_parallel_copy is enabled in config.

        Args:
            use_structured_output: Whether to use structured output format

        Returns:
            A list of dictionaries containing the processed contacts and their email copy results.
        """
        # Load research results
        research_results = self.load_research_results()

        # Get batch of contacts within specified row range
        contacts_to_process = self.get_contact_batch(research_results)
        
        # Check if parallel processing is enabled
        if self.config["processing"]["run_parallel"]:
            self.logger.info(f"Running in parallel mode with batch size: {self.config['processing']['batch_size']}")
            
            # Use asyncio to run contacts in parallel
            try:
                # Create event loop if needed
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                
                # Process contacts in batches to control concurrency
                results = []
                batch_size = self.config["processing"]["batch_size"]
                
                # Process in batches
                for i in range(0, len(contacts_to_process), batch_size):
                    batch = contacts_to_process[i:i+batch_size]
                    self.logger.info(f"Processing batch {i//batch_size + 1}/{(len(contacts_to_process) + batch_size - 1)//batch_size} ({len(batch)} contacts)")
                    
                    # Run this batch asynchronously
                    batch_results = loop.run_until_complete(self.process_contacts_async(batch, use_structured_output))
                    results.extend(batch_results)
                    
                self.logger.info(f"Successfully generated {len(results)} emails")
                return results
                
            except Exception as e:
                self.logger.error(f"Error in parallel processing: {str(e)}")
                self.logger.info("Falling back to sequential processing")
                # Fall back to sequential processing
        
        # Sequential processing (original method)
        results = []
        for research_result in contacts_to_process:
            try:
                result = self.generate_email_for_contact(research_result, use_structured_output=use_structured_output)
                results.append(result)
            except ValueError as e:
                error_msg = str(e)
                if "Template variables not found in CSV data" in error_msg:
                    # Handle template variable errors
                    self.logger.error(f"Template error for contact {research_result.get('person_first_name', '')} {research_result.get('person_last_name', '')}: {error_msg}")
                    self.logger.error("Please ensure your template variables match your CSV column names")
                else:
                    # Handle other ValueError cases
                    self.logger.error(f"ValueError generating email for contact, error message: {error_msg}")
            except Exception as e:
                # Handle other errors
                self.logger.error(f"Error generating email for contact, error message: {str(e)}")

        self.logger.info(f"Generated emails for {len(results)} contacts")
        return results

    async def generate_email_for_contact_async(self, csv_with_research: Dict[str, Any], use_structured_output: bool = True) -> Dict[str, Any]:
        """
        Asynchronous version of generate_email_for_contact.

        Args:
            research_result: A dictionary containing research result information.
            use_structured_output: Whether to use structured output format

        Returns:
            A dictionary containing the email copy and file paths.
        """
        self.logger.info(f"Generating email for: {csv_with_research}")
        self.logger.info(csv_with_research)
        self.logger.info("hello")
        person_first_name = csv_with_research.get("person_first_name", "")
        person_last_name = csv_with_research.get("person_last_name", "")
        
        self.logger.info(f"Generating email for: {person_first_name} {person_last_name}")

        # Create a folder for this contact - using first and last name
        if person_first_name and person_last_name:
            folder_name = f"{person_first_name}_{person_last_name}".lower().replace(" ", "_")
        elif person_first_name:
            folder_name = person_first_name.lower().replace(" ", "_")
        elif person_last_name:
            folder_name = person_last_name.lower().replace(" ", "_")
        else:
            folder_name = "unknown"

        contacts_dir = self.output_dir / "contacts"
        contacts_dir.mkdir(exist_ok=True)
        contact_dir = contacts_dir / folder_name
        contact_dir.mkdir(exist_ok=True)

        self.logger.debug(f"Created contact directory: {contact_dir}")

        # Use research_content directly from the CSV data
        # No need to read from the file as we get it from the CSV

        # Generate the copy prompt using template - pass the entire dictionary
        try:
            copy_prompt = process_template(
                template_path=self.prompt_template_path,
                params=csv_with_research
            )
        except ValueError as e:
            self.logger.error(f"Template error for {person_first_name} {person_last_name}: {str(e)}")
            raise

        # Save the prompt to a file
        prompt_file = contact_dir / "copy_prompt.md"
        with open(prompt_file, "w", encoding="utf-8") as file:
            display_name = f"{person_first_name} {person_last_name}".strip()
            if not display_name:
                display_name = "Unknown"
            file.write(f"# Email Copy Prompt for: {display_name}\n\n")
            file.write(f"## Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            file.write(f"## Prompt Content\n\n")
            file.write(copy_prompt)  # Write the prompt directly without code block formatting

        self.logger.debug(f"Saved copy prompt to: {prompt_file}")
        
        # Query OpenAI asynchronously
        pricing_info = None
        if use_structured_output:
            structured_email, pricing_info = await self.query_llm_async(copy_prompt, structured_output=self.StructuredEmail)

            # Save structured output to JSON file
            structured_file = contact_dir / "email_structured.json"
            
            # Check if we got a StructuredEmail instance or fallback to string
            if isinstance(structured_email, self.StructuredEmail):
                with open(structured_file, "w", encoding="utf-8") as file:
                    json.dump(structured_email.model_dump(), file, indent=2)
                self.logger.debug(f"Saved structured email to: {structured_file}")
                
                # Format the email content from structured output
                email_content = self._format_structured_email(structured_email.model_dump(), csv_with_research)
            else:
                # Handle case where we got a string instead of a structured output
                self.logger.warning(f"Did not receive structured output, got {type(structured_email)} instead")
                # Create a simple structure with the content
                simple_structure = {
                    "content": structured_email if isinstance(structured_email, str) else str(structured_email)
                }
                with open(structured_file, "w", encoding="utf-8") as file:
                    json.dump(simple_structure, file, indent=2)
                email_content = self._format_structured_email(simple_structure, csv_with_research)
        else:
            # Traditional approach without structured output - returns raw text
            raw_content, pricing_info = await self.query_llm_async(copy_prompt)
            # Create a simple structure with the content
            simple_structure = {
                "content": raw_content
            }
            email_content = self._format_structured_email(simple_structure, csv_with_research)

        # Save response to MD file
        email_file = contact_dir / "response.md"
        with open(email_file, "w", encoding="utf-8") as file:
            display_name = f"{person_first_name} {person_last_name}".strip()
            if not display_name:
                display_name = "Unknown"
            file.write(f"# Email for: {display_name}\n\n")
            
            # Write the structured JSON at the top instead of formatted email
            file.write(f"## JSON Response\n\n")
            file.write("```json\n")
            
            # Determine the JSON content to write based on what we have
            if use_structured_output and isinstance(structured_email, self.StructuredEmail):
                # If we have a proper structured output model
                json_content = json.dumps(structured_email.model_dump(), indent=2)
            elif 'structured_file' in locals():
                # If we have already created a structured file, read from it
                try:
                    with open(structured_file, "r", encoding="utf-8") as f:
                        structured_data = json.load(f)
                        json_content = json.dumps(structured_data, indent=2)
                except Exception:
                    # Fallback to simple structure if file can't be read
                    json_content = json.dumps(simple_structure, indent=2)
            else:
                # Fallback to simple structure
                json_content = json.dumps(simple_structure, indent=2)
                
            file.write(json_content)
            file.write("\n```\n\n")
            
            # Add pricing information if available
            if pricing_info:
                file.write(self.display_pricing(pricing_info))
                file.write("\n")
            
            # Now write all CSV columns with proper newline encoding at the bottom
            file.write("## Contact Data\n\n")
            
            max_chars = 40  # Maximum characters before truncation
            
            for key, value in csv_with_research.items():
                # Convert to string 
                str_value = str(value) if value is not None else ""
                
                # Handle all values consistently:
                # 1. Replace actual newlines with literal "\n" for display
                display_value = str_value.replace("\n", "\\n")
                
                # 2. Truncate if still too long
                if len(display_value) > max_chars:
                    display_value = display_value[:max_chars] + "..."
                
                # 3. Write field with consistent formatting
                file.write(f"- **{key}**: {display_value}\n")

        self.logger.debug(f"Saved response to: {email_file}")

        # Save to output CSV
        result = self.save_to_output_csv(
            contact=csv_with_research,
            email_content=email_content,
            output_dir=str(contact_dir),
            prompt_file=str(prompt_file),
            email_file=str(email_file),
            structured_file=str(structured_file),
            copy_pricing_info=pricing_info
        )

        return result

    async def process_contacts_async(self, contacts: List[Dict[str, Any]], use_structured_output: bool = True) -> List[Dict[str, Any]]:
        """
        Process the specified contacts asynchronously.

        Args:
            contacts: List of contacts to process
            use_structured_output: Whether to use structured output format

        Returns:
            A list of dictionaries containing the processed contacts and their email copy results.
        """
        tasks = []
        for contact in contacts:
            task = asyncio.create_task(self.generate_email_for_contact_async(contact, use_structured_output))
            tasks.append(task)
        
        results = []
        for task in asyncio.as_completed(tasks):
            try:
                result = await task
                results.append(result)
            except ValueError as e:
                error_msg = str(e)
                if "Template variables not found in CSV data" in error_msg:
                    # Handle template variable errors - log without specific contact info since we're async
                    self.logger.error(f"Template error for contact: {error_msg}")
                    self.logger.error("Please ensure your template variables match your CSV column names")
                else:
                    # Handle other ValueError cases
                    self.logger.error(f"ValueError generating email for contact, error message: {error_msg}")
            except Exception as e:
                # Handle other errors
                self.logger.error(f"Error generating email for contact, error message: {str(e)}")
        
        return results

    def _flatten_json(self, data: Any, prefix: str = None, path: List[str] = None) -> Dict[str, Any]:
        """
        Recursively flatten a nested JSON structure into dot-notation key-value pairs.
        
        Args:
            data: The data to flatten (can be dict, list, or primitive)
            prefix: The prefix to use for all flattened keys (defaults to "copy__response")
            path: Current path in the traversal (used internally)
            
        Returns:
            A dictionary with flattened key-value pairs
        """
        # Set default prefix if not provided
        if prefix is None:
            # If no custom prefix is set in the prompt file, use "copy_response"
            # Otherwise, use "copy_<prefix>_response"
            if not self.csv_column_prefix:
                prefix = "copy__response"
            else:
                prefix = f"copy_{self.csv_column_prefix}_response"
            
        if path is None:
            path = []
            
        flattened = {}
        
        if isinstance(data, dict):
            for key, value in data.items():
                new_path = path + [key]
                if isinstance(value, (dict, list)):
                    flattened.update(self._flatten_json(value, prefix, new_path))
                else:
                    # Only include if value is a string, number, or boolean
                    if isinstance(value, (str, int, float, bool)):
                        column_name = f"{prefix}_{'_'.join(new_path)}"
                        flattened[column_name] = value
        elif isinstance(data, list):
            for i, item in enumerate(data):
                new_path = path + [str(i)]
                if isinstance(item, (dict, list)):
                    flattened.update(self._flatten_json(item, prefix, new_path))
                else:
                    # Only include if value is a string, number, or boolean
                    if isinstance(item, (str, int, float, bool)):
                        column_name = f"{prefix}_{'_'.join(new_path)}"
                        flattened[column_name] = item
                        
        return flattened

    def save_to_output_csv(
        self, contact: Dict[str, Any], 
        email_content: str, 
        output_dir: str, 
        prompt_file: str, 
        email_file: str, 
        structured_file: str,
        copy_pricing_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Save the email copy results to the output CSV file, preserving all original CSV columns.

        Args:
            contact: The original contact data dictionary with all CSV columns.
            email_content: The generated email content.
            output_dir: The path to the contact's output directory.
            prompt_file: The path to the prompt file.
            email_file: The path to the response.md file.
            structured_file: The path to the structured JSON file.
            copy_pricing_info: Optional pricing information for the copy generation.
            
        Returns:
            The complete output row with all data that was written to the CSV.
        """
        # Use a run-specific CSV file in the run directory
        output_csv_path = self.output_dir / "output.csv"
        self.logger.debug(f"Saving email results to output CSV: {output_csv_path}")

        # Check if the file exists to determine if we need to write headers
        file_exists = output_csv_path.exists()

        # Create a new row with all original contact data
        output_row = contact.copy()
        
        # Get the prefix to use for all copy-related fields
        prefix = self.csv_column_prefix
        
        # Add additional email-related fields - all with the custom prefix
        output_row.update({
            f"copy_{prefix}_output_directory": output_dir,
            f"copy_{prefix}_prompt_file": prompt_file,
            f"copy_{prefix}_response_file": email_file,
            f"copy_{prefix}_json_file": structured_file,
            f"copy_{prefix}_email_content": email_content,
            f"copy_{prefix}_agent_completed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })
        
        # Add pricing information if available
        if copy_pricing_info:
            output_row.update(
                {
                    f"copy_{prefix}_model": copy_pricing_info.get("model"),
                    f"copy_{prefix}_input_tokens": copy_pricing_info.get("input_tokens"),
                    f"copy_{prefix}_output_tokens": copy_pricing_info.get("output_tokens"),
                    f"copy_{prefix}_input_token_cost": copy_pricing_info.get("input_token_cost"),
                    f"copy_{prefix}_output_token_cost": copy_pricing_info.get("output_token_cost"),
                    f"copy_{prefix}_total_token_cost": copy_pricing_info.get("total_token_cost"),
                    f"copy_{prefix}_total_cost": copy_pricing_info.get("total_cost"),
                }
            )

        # Load and parse the structured JSON file to add individual fields
        try:
            with open(structured_file, "r", encoding="utf-8") as f:
                structured_data = json.load(f)
                
            # Flatten the structured data and add to output row
            self.logger.debug(f"Flattening JSON with prefix: {prefix}")
            
            # For structured output fields, use format "copy_<prefix>_response_<field>"
            flattened_data = self._flatten_json(structured_data, prefix=f"copy_{prefix}_response")
            output_row.update(flattened_data)
                        
        except Exception as e:
            self.logger.warning(f"Error parsing structured JSON file: {str(e)}")
            # Continue without the structured fields if there's an error

        with open(output_csv_path, "a", newline="", encoding="utf-8") as csvfile:
            # If file doesn't exist, get all fieldnames from the output_row
            # This will include all original columns plus our added ones
            if not file_exists:
                fieldnames = list(output_row.keys())
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
            else:
                # If file exists, read the header to maintain column order
                with open(output_csv_path, "r", newline="", encoding="utf-8") as existing_file:
                    reader = csv.reader(existing_file)
                    fieldnames = next(reader)  # Get existing header row
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # Write the row with all original contact data and new fields
            writer.writerow(output_row)

        # Get person's name from the contact dictionary for logging
        person_first_name = contact.get("person_first_name", "")
        person_last_name = contact.get("person_last_name", "")
        display_name = f"{person_first_name} {person_last_name}".strip()
        if not display_name:
            display_name = "Unknown"
        self.logger.debug(f"Email results for {display_name} saved to output CSV")
        
        return output_row

    def execute(self) -> Dict[str, Any]:
        """
        Executes the copy agent process and returns results.
        
        This is the standardized entry point called by the orchestrator.
        
        Returns:
            Dict containing output CSV path and metrics.
        """
        self.logger.info("Executing Email Copy Agent")
        
        # Run the process_contacts method
        results = self.process_contacts(use_structured_output=True)
        
        # Return a dictionary with the output CSV path and relevant metrics
        return {
            "output_csv": str(self.output_dir / "output.csv"),
            "processed_count": len(results) if results else 0
        }


