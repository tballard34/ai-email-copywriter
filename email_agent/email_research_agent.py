"""
Email Research Agent

This module handles processing contacts from a CSV file and using Perplexity Sonar for research
"""

import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import asyncio
import importlib.util
import sys

from email_agent.utils.template_utils import process_template
from email_agent.llm_apis.call_llm import query_llm_async
from email_agent.base_step import BaseStep


class EmailResearchAgent(BaseStep):
    """
    Agent responsible for processing contacts and generating research using Perplexity AI.
    
    Features:
    - Generates detailed research reports on contacts and companies
    - Supports customizable column naming through csv_column_prefix in prompt files
    - When prefix is provided, generates column names like research_<prefix>_content
    - Without a prefix, uses double underscore format (research__content)
    - Creates a separate output folder for each run with contact-specific subfolders
    """

    def __init__(self, config_dict: Dict[str, Any]):
        """
        Initialize the email research agent.

        Args:
            config: Configuration object from config_manager
        """
        # Initialize logging
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing Email Research Agent")
        
        self.logger.debug(f"config_dict: {config_dict}")

        # Store the config
        self.config = config_dict

        # Log mode - using dictionary access
        if self.config["mode"]["live_mode"]:
            self.logger.info("Running in LIVE MODE - API calls will be made")
        else:
            self.logger.info("Running in MOCK MODE - no actual API calls will be made")

        self.logger.info("Sources will be included in research results")

        # Get the template path - using dictionary access
        self.prompt_template_path = self.config["paths"]["research"]["prompt"]
        self.logger.info(f"Using research prompt template: {self.prompt_template_path}")
        
        # Load the csv_column_prefix from the prompt file if available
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
            
            # Get the csv_column_prefix if available, default to empty string
            self.csv_column_prefix = getattr(module, "csv_column_prefix", "")
            if self.csv_column_prefix:
                self.logger.debug(f"Using CSV column prefix: {self.csv_column_prefix}")
            else:
                self.logger.debug("No CSV column prefix specified, using default column names")
                
            # Get the system_prompt if available, default to None
            self.system_prompt = getattr(module, "system_prompt", None)
            if self.system_prompt:
                self.logger.debug(f"Using system prompt from prompt file")
            else:
                self.logger.debug("No system prompt specified in prompt file")
                
        except Exception as e:
            self.logger.warning(f"Failed to load csv_column_prefix from prompt file: {str(e)}")
            self.csv_column_prefix = ""

        # Validate API key (skip in mock mode)
        if self.config["mode"]["live_mode"] and not self.config["api"]["perplexity_api_key"]:
            raise ValueError("Perplexity API key is required but not provided")

        # Create output directory
        self.output_dir = Path(self.config["paths"]["research"]["output"])
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"Using output directory: {self.output_dir}")
        self.logger.info("Email Research Agent initialized successfully")

    def load_csv_data(self, csv_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Load data from a CSV file.

        Args:
            csv_path: Optional path to the CSV file. Uses the one from settings if not provided.

        Returns:
            List of dictionaries containing the CSV data, with column names as keys.
        """
        # 1. Use provided path if available
        if not csv_path:
            csv_path = self.config["paths"]["research"]["input"]
        
        self.logger.debug(f"Looking for CSV data from path: {csv_path}")
        
        # 2. Handle different path formats
        path = Path(csv_path)
        
        # Case: path/to/dir/* pattern
        if csv_path.endswith("/*"):
            path = Path(csv_path[:-2])  # Remove /* suffix
            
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
                    
            # Check for CSVs directly in the base dir
            csv_files = list(path.glob("*.csv"))
            if csv_files:
                newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                self.logger.info(f"Using most recent CSV file in base directory: {newest_csv}")
                return self._load_csv_file(newest_csv)
                
            raise FileNotFoundError(f"No CSV files found in {path} or its run_* subdirectories")
        
        # Case: path ends with output.csv explicitly
        elif csv_path.endswith("output.csv"):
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
        """
        try:
            with open(csv_path, "r", encoding="utf-8-sig") as file:  # Use utf-8-sig to handle BOM
                reader = csv.DictReader(file)
                # Clean up fieldnames to remove any BOM characters
                reader.fieldnames = [field.strip("\ufeff") for field in reader.fieldnames]
                data = [row for row in reader]
                self.logger.info(f"Successfully loaded {len(data)} rows from CSV file")
                return data
        except Exception as e:
            self.logger.error(f"Error loading CSV data from {csv_path}: {str(e)}")
            raise

    def get_contact_batch(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Get a batch of contacts from the CSV data based on start_row_research and end_row_research settings.

        Args:
            data: The full CSV data as a list of dictionaries.

        Returns:
            A subset of the CSV data based on start_row_research and end_row_research settings.
        """
        start_row_research = self.config["processing"]["start_row"]
        end_row_research = self.config["processing"]["end_row"] or len(data)

        self.logger.debug(f"Processing contacts from row {start_row_research} to {end_row_research}")

        # Ensure indices are within bounds
        start_row_research = max(0, min(start_row_research, len(data)))
        end_row_research = max(start_row_research, min(end_row_research, len(data)))

        return data[start_row_research:end_row_research]

    async def generate_research_for_contact(self, contact: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate research for a single contact using Perplexity AI.

        Args:
            contact: A dictionary containing contact information.

        Returns:
            A dictionary containing the original contact data and the research results.
            
        Raises:
            ValueError: If required fields (person_first_name, person_last_name) are missing.
        """
        # Validate required fields
        if not contact.get("person_first_name") or not contact.get("person_last_name"):
            raise ValueError("Both 'person_first_name' and 'person_last_name' are required fields in the CSV")
            
        person_first_name = contact["person_first_name"]
        person_last_name = contact["person_last_name"]
        
        self.logger.info(f"Generating research for: {person_first_name} {person_last_name}")

        # Create a folder for this contact
        folder_name = f"{person_first_name}_{person_last_name}".lower().replace(" ", "_")
        contacts_dir = self.output_dir / "contacts"
        contacts_dir.mkdir(exist_ok=True)
        contact_dir = contacts_dir / folder_name
        contact_dir.mkdir(exist_ok=True)

        self.logger.debug(f"Created contact directory: {contact_dir}")

        # Generate the research prompt using template - pass the entire contact dictionary
        research_prompt = process_template(
            template_path=self.prompt_template_path,
            params=contact
        )
        
        self.logger.info(f"Research prompt: {research_prompt}")

        # Save the prompt to a file
        prompt_file = contact_dir / "prompt.md"
        with open(prompt_file, "w", encoding="utf-8") as file:
            file.write(f"# Research Prompt for: {person_first_name} {person_last_name}\n\n")
            file.write(f"## Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            file.write(f"## Prompt Content\n\n```\n{research_prompt}\n```\n")

        self.logger.debug(f"Saved research prompt to: {prompt_file}")

        # Use centralized query_llm_async instead of calling perplexity directly
        try:
            response = await query_llm_async(
                user_prompt=research_prompt,
                model_provider=self.config["llm"]["model_provider"],
                model=self.config["llm"]["model"],
                config_dict=self.config,
                mock_mode=not self.config["mode"]["live_mode"],
                temperature=self.config["llm"]["temperature"],
                max_tokens=self.config["llm"]["max_tokens"],
                include_sources=True,  # Perplexity-specific parameter
                search_context_size=self.config["search_depth"],
                system_prompt=self.system_prompt,
            )
            
            # Extract the research content, citations, and pricing info from the response
            research_content, citations, pricing_info = response
        except ValueError as e:
            if "Perplexity API rate limit exceeded" in str(e):
                self.logger.warning(f"Rate limit (429) encountered for {person_first_name} {person_last_name}, will retry later")
                raise ValueError(f"Rate limited (429): {str(e)}")
            else:
                raise

        # Save response to MD file
        response_file = contact_dir / "response.md"
        with open(response_file, "w", encoding="utf-8") as file:
            # First, write the research content without any headers
            file.write(research_content)
            
            # Add citations section
            file.write("\n\n# Sources\n\n")
            for i, citation in enumerate(citations, 1):
                file.write(f"{i}. {citation}\n")
                
            # Add metadata at the bottom
            file.write("\n\n# Metadata\n\n")
            
            # Helper function to truncate long values
            def truncate_value(value, max_length=50):
                value_str = str(value)
                if len(value_str) > max_length:
                    return f"{value_str[:max_length]}..."
                return value_str
            
            # Write contact information (all CSV fields)
            file.write("## Contact Information\n")
            for key, value in contact.items():
                if value:  # Only include non-empty values
                    truncated_value = truncate_value(value)
                    file.write(f"**{key}:** {truncated_value}\n")
            
            # Write generation metadata
            file.write(f"\n**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            # Add CSV column prefix info
            if self.csv_column_prefix:
                file.write(f"\n**CSV Column Prefix:** {self.csv_column_prefix}\n")
                file.write(f"**CSV Column Format:** research_{self.csv_column_prefix}_field_name\n")
            else:
                file.write("\n**CSV Column Format:** research__field_name (double underscore)\n")
            
            # Add pricing information programmatically
            file.write("\n## Perplexity API Usage\n")
            # Define a readable mapping for pricing keys
            pricing_display = {
                "model": "Model",
                "search_context_size": "Search Context Size",
                "input_tokens": "Input Tokens",
                "output_tokens": "Output Tokens",
                "input_token_cost": "Input Token Cost",
                "output_token_cost": "Output Token Cost",
                "total_token_cost": "Total Token Cost",
                "search_cost": "Search Cost",
                "total_cost": "Total Cost"
            }
            
            # Write each pricing info item
            for key, display_name in pricing_display.items():
                if key in pricing_info:
                    # Format currency values as cents
                    if "cost" in key:
                        # Convert dollars to cents (multiply by 100)
                        cents_value = pricing_info[key] * 100
                        file.write(f"**{display_name}:** {cents_value:.2f}¢\n")
                    else:
                        file.write(f"**{display_name}:** {pricing_info[key]}\n")

        self.logger.debug(f"Saved research response to: {response_file}")

        # Format citations for CSV
        formatted_citations = "; ".join(citations)
            
        # Save to output CSV with the new file paths and citations
        result = self.save_to_output_csv(
            contact=contact, 
            research_content=research_content, 
            research_output_dir=str(contact_dir),
            research_citations=formatted_citations,
            research_raw_citations=citations,
            research_prompt_file=str(prompt_file),
            research_response_file=str(response_file),
            research_pricing_info=pricing_info,
            prefix=self.csv_column_prefix
        )
        
        # Also add research_output_dir for backward compatibility
        result["output_dir"] = str(contact_dir)
        
        return result

    async def process_contacts(self) -> List[Dict[str, Any]]:
        """
        Process the contacts from the CSV file and generate research for each.
        If run_parallel_research is True, processes contacts in parallel batches.
        Otherwise, processes them synchronously.

        Returns:
            A list of dictionaries containing the contacts and their research results.
        """
        # Load data from CSV
        data = self.load_csv_data()

        # Get the batch of contacts to process
        contacts_to_process = self.get_contact_batch(data)
        
        # Check if we should run in parallel mode
        if self.config["processing"]["run_parallel"]:
            self.logger.info("Running research in parallel mode")
            return await self._process_contacts_parallel(contacts_to_process)
        else:
            self.logger.info("Running research in synchronous mode")
            return await self._process_contacts_sync(contacts_to_process)

    async def _process_contacts_sync(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process contacts synchronously, one at a time.
        
        Args:
            contacts: List of contacts to process
            
        Returns:
            List of processed contact results
        """
        results = []
        for contact in contacts:
            try:
                result = await self.generate_research_for_contact(contact)
                results.append(result)
            except ValueError as e:
                self._handle_contact_error(contact, e)
            except Exception as e:
                self.logger.error(f"Error processing contact: {str(e)}")
                
        self.logger.info(f"Processed {len(results)} contacts synchronously")
        return results

    async def _process_contacts_parallel(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process contacts in parallel batches using asyncio.
        
        Args:
            contacts: List of contacts to process
            
        Returns:
            List of processed contact results
        """
        results = []
        batch_size = self.config["processing"]["batch_size"]
        
        # Process contacts in batches
        for i in range(0, len(contacts), batch_size):
            batch = contacts[i:i + batch_size]
            self.logger.info(f"Processing batch of {len(batch)} contacts (total processed: {i})")
            
            # Create tasks for each contact in the batch with timeout
            tasks = []
            for contact in batch:
                task = asyncio.create_task(self._process_single_contact_with_timeout(contact))
                tasks.append(task)
            
            # Wait for all tasks in this batch to complete
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results and handle any exceptions
            for result in batch_results:
                if isinstance(result, Exception):
                    self.logger.error(f"Error in batch processing: {str(result)}")
                elif result is not None:
                    results.append(result)
            
            # Add a delay between batches to avoid rate limiting
            if i + batch_size < len(contacts):
                delay = 5  # 5 seconds between batches
                self.logger.info(f"Waiting {delay} seconds before processing next batch to avoid rate limiting...")
                await asyncio.sleep(delay)
        
        self.logger.info(f"Processed {len(results)} contacts in parallel")
        return results
        
    async def _process_single_contact_with_timeout(self, contact: Dict[str, Any], timeout: int = 45) -> Optional[Dict[str, Any]]:
        """
        Process a single contact with timeout and retry logic.
        
        Args:
            contact: Contact data to process
            timeout: Timeout in seconds for the API call (default: 120)
            
        Returns:
            Processed contact result or None if error occurred
        """
        max_retries = 3
        retry_count = 0
        base_delay = 10  # Start with 10 seconds delay
        
        person_name = f"{contact.get('person_first_name', '')} {contact.get('person_last_name', '')}".strip()
        
        while retry_count <= max_retries:
            try:
                # Process the contact with timeout
                return await asyncio.wait_for(
                    self._process_single_contact(contact),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                if retry_count < max_retries:
                    retry_count += 1
                    # Exponential backoff for timeouts: 10s, 20s, 40s
                    delay = base_delay * (2 ** (retry_count - 1))
                    # Increase timeout by 30 seconds each retry
                    timeout += 15
                    self.logger.warning(f"Timeout for {person_name}, retrying in {delay} seconds with {timeout}s timeout (retry {retry_count}/{max_retries})")
                    await asyncio.sleep(delay)
                else:
                    self.logger.error(f"Final timeout error for {person_name} after {max_retries} retries")
                    return None
            except ValueError as e:
                if "Rate limited (429)" in str(e) and retry_count < max_retries:
                    retry_count += 1
                    # Exponential backoff: 10s, 20s, 40s
                    delay = base_delay * (2 ** (retry_count - 1))
                    self.logger.warning(f"Rate limit hit for {person_name}, retrying in {delay} seconds (retry {retry_count}/{max_retries})")
                    await asyncio.sleep(delay)
                else:
                    self.logger.error(f"Error processing {person_name}: {str(e)}")
                    return None
            except Exception as e:
                self.logger.error(f"Error in _process_single_contact_with_timeout for {person_name}: {str(e)}")
                return None
                
        self.logger.error(f"Failed to process {person_name} after {max_retries} retries")
        return None
            
    async def _process_single_contact(self, contact: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a single contact with error handling.
        
        Args:
            contact: Contact data to process
            
        Returns:
            Processed contact result or None if error occurred
        """
        try:
            return await self.generate_research_for_contact(contact)
        except ValueError as e:
            self._handle_contact_error(contact, e)
            return None
        except Exception as e:
            person_name = f"{contact.get('person_first_name', '')} {contact.get('person_last_name', '')}".strip()
            self.logger.error(f"Error processing contact {person_name}: {str(e)}")
            return None

    def _handle_contact_error(self, contact: Dict[str, Any], error: ValueError):
        """
        Handle errors that occur during contact processing.
        
        Args:
            contact: The contact that caused the error
            error: The error that occurred
        """
        error_msg = str(error)
        if "Template variables not found in CSV data" in error_msg:
            self.logger.error(f"Template error for contact {contact.get('person_first_name', '')} {contact.get('person_last_name', '')}: {error_msg}")
            self.logger.error("Please ensure your template variables match your CSV column names")
        elif "person_first_name" in error_msg or "person_last_name" in error_msg:
            self.logger.error(f"Skipping contact - {error_msg}: {contact}")
        else:
            self.logger.error(f"Error processing contact: {error_msg}")

    def save_to_output_csv(
        self,
        contact: Dict[str, Any],
        research_content: str,
        research_output_dir: str,
        research_citations: Optional[str] = None,
        research_raw_citations: Optional[List[str]] = None,
        research_prompt_file: Optional[str] = None,
        research_response_file: Optional[str] = None,
        research_pricing_info: Optional[Dict[str, Any]] = None,
        prefix: Optional[str] = "",
    ) -> Dict[str, Any]:
        """
        Save the research results to the output CSV file, preserving all original CSV columns.

        Args:
            contact: The original contact data dictionary with all CSV columns.
            research_content: The research content generated.
            research_output_dir: The path to the contact's output directory.
            research_citations: Optional formatted citations string for CSV.
            research_raw_citations: Optional list of citations (original format).
            research_prompt_file: Optional path to the prompt file.
            research_response_file: Optional path to the response file.
            research_pricing_info: Optional pricing information from Perplexity API.

        Note:
            This method preserves all original columns from the input CSV and adds new columns
            for the research results, output paths, and timestamps.
            If csv_column_prefix is set, column names will be prefixed with "research_<prefix>_"
            instead of just "research_".

        Returns:
            The complete output row with all data that was written to the CSV.
        """
        # Use a run-specific CSV file in the run directory
        output_csv_path = self.output_dir / "output.csv"
        self.logger.debug(f"Saving research results to output CSV: {output_csv_path}")

        # Check if the file exists to determine if we need to write headers
        file_exists = output_csv_path.exists()

        # Create a new row with all original contact data
        output_row = contact.copy()

        # Add additional research-related fields
        output_row.update(
            {
                f"research_{prefix}_output_directory": research_output_dir,
                f"research_{prefix}_prompt_file": research_prompt_file or f"{research_output_dir}/prompt.md",
                f"research_{prefix}_response_file": research_response_file or f"{research_output_dir}/response.md",
                f"research_{prefix}_content": research_content,
                f"research_{prefix}_completed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                f"research_{prefix}_citations_formatted": research_citations if research_citations else None,
                f"research_{prefix}_citations": research_raw_citations,  # Include the raw citations list
            }
        )

        # Add pricing information if available
        if research_pricing_info:
            output_row.update(
                {
                    f"research_{prefix}_model": research_pricing_info.get("model"),
                    f"research_{prefix}_search_context_size": research_pricing_info.get("search_context_size"),
                    f"research_{prefix}_input_tokens": research_pricing_info.get("input_tokens"),
                    f"research_{prefix}_output_tokens": research_pricing_info.get("output_tokens"),
                    f"research_{prefix}_input_token_cost": research_pricing_info.get("input_token_cost"),
                    f"research_{prefix}_output_token_cost": research_pricing_info.get("output_token_cost"),
                    f"research_{prefix}_total_token_cost": research_pricing_info.get("total_token_cost"),
                    f"research_{prefix}_search_cost": research_pricing_info.get("search_cost"),
                    f"research_{prefix}_total_cost": research_pricing_info.get("total_cost"),
                }
            )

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
        self.logger.debug(f"Research results for {display_name} saved to output CSV")

        return output_row

    def execute(self) -> Dict[str, Any]:
        """
        Executes the research agent process and returns results.
        
        This is the standardized entry point called by the orchestrator.
        
        Returns:
            Dict containing output CSV path and metrics.
        """
        self.logger.info("Executing Email Research Agent")
        
        # Run the async process_contacts method synchronously
        results = asyncio.run(self.process_contacts())
        
        # Return a dictionary with the output CSV path and relevant metrics
        return {
            "output_csv": str(self.output_dir / "output.csv"),
            "processed_count": len(results) if results else 0
        }
