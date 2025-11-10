"""
Email Writer module that generates emails using spintax templates.

This module processes input data from a CSV file and generates
emails using a specified spintax template. It's designed to run
after the research and copy generation phases.
"""

import csv
import glob
import importlib.util
import json
import logging
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from email_agent.utils.spintax_utils import load_spintax_template, process_spintax
from email_agent.base_step import BaseStep

logger = logging.getLogger(__name__)


class EmailWriter(BaseStep):
    """
    Email Writer class that generates emails using spintax templates.
    
    This class reads contact data from a CSV file and uses a spintax
    template to generate personalized emails.
    """
    
    def __init__(self, config_dict: Dict[str, Any]):
        """
        Initialize the email writer.
        
        Args:
            config_dict: Configuration dictionary containing settings
        """
        logger.debug(f"config_dict: {config_dict}")
        
        self.config = config_dict
        self.mode = "live" if self.config["mode"]["live_mode"] else "mock"
        logger.info(f"Email Writer initialized in {self.mode} mode")
        
        # Load spintax template
        self.spintax_template_path = self.config["paths"]["writer"]["spintax"]
        try:
            # Load the module to get csv_column_prefix
            self.spintax_template, self.csv_column_prefix = self._load_spintax_template()
            logger.info(f"Loaded spintax template from {self.spintax_template_path}")
            if self.csv_column_prefix:
                logger.info(f"Using CSV column prefix: {self.csv_column_prefix}")
            else:
                logger.info("No CSV column prefix specified, using default column names")
        except Exception as e:
            logger.error(f"Failed to load spintax template: {str(e)}")
            raise
    
    def _load_spintax_template(self) -> Tuple[str, str]:
        """
        Load the spintax template and extract csv_column_prefix if available.
        
        Returns:
            Tuple of (spintax_template, csv_column_prefix)
        """
        # Get the absolute path to the template file
        template_path = Path(self.spintax_template_path).resolve()
        
        # Create a module spec from the file path
        spec = importlib.util.spec_from_file_location("spintax_module", template_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load module from {template_path}")
            
        # Create a new module based on the spec
        module = importlib.util.module_from_spec(spec)
        sys.modules["spintax_module"] = module
        
        # Execute the module
        spec.loader.exec_module(module)
        
        # Get the spintax template from the module
        spintax_template = getattr(module, "email_spintax", "")
        if not spintax_template:
            raise ValueError(f"email_spintax variable not found in {template_path}")
        
        # Get the csv_column_prefix if available, default to empty string
        csv_column_prefix = getattr(module, "csv_column_prefix", "")
        
        return spintax_template, csv_column_prefix
    
    def read_csv_data(self, csv_path: str) -> List[Dict[str, str]]:
        """
        Read data from CSV file.
        
        Args:
            csv_path: Path to the CSV file
            
        Returns:
            List of dictionaries, each representing a row in the CSV
        """
        # Handle path formats consistently
        path = Path(csv_path)
        
        # If path is a folder-based input with wildcard pattern (e.g., "output-copy/*")
        if csv_path.endswith("/*"):
            base_dir = Path(csv_path[:-2])  # Remove the /* part
            
            if not base_dir.exists():
                logger.error(f"Directory does not exist: {base_dir}")
                raise FileNotFoundError(f"Directory not found: {base_dir}")
            
            # First, check for output.csv in the base directory
            output_csv = base_dir / "output.csv"
            if output_csv.exists():
                logger.info(f"Using output.csv from directory: {base_dir}")
                return self._load_csv_file(str(output_csv))
            
            # Otherwise, find the most recent CSV file
            csv_files = list(base_dir.glob("*.csv"))
            if csv_files:
                newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                logger.info(f"Using most recent CSV file from directory: {newest_csv}")
                return self._load_csv_file(str(newest_csv))
                
            logger.error(f"No CSV files found in {base_dir}")
            raise FileNotFoundError(f"No CSV files found in {base_dir}")
            
        # If path ends with output.csv explicitly
        elif csv_path.endswith("output.csv"):
            if not path.exists():
                logger.error(f"CSV file not found: {path}")
                raise FileNotFoundError(f"CSV file not found: {path}")
            logger.info(f"Using explicitly specified output.csv: {path}")
            return self._load_csv_file(str(path))
            
        # If path is a directory
        elif path.is_dir():
            output_csv = path / "output.csv"
            if output_csv.exists():
                logger.info(f"Using output.csv from directory: {path}")
                return self._load_csv_file(str(output_csv))
                
            # Fall back to any CSV
            csv_files = list(path.glob("*.csv"))
            if csv_files:
                newest_csv = sorted(csv_files, key=lambda f: f.stat().st_mtime, reverse=True)[0]
                logger.info(f"Using most recent CSV file in directory: {newest_csv}")
                return self._load_csv_file(str(newest_csv))
                
            logger.error(f"No CSV files found in directory: {path}")
            raise FileNotFoundError(f"No CSV files found in directory: {path}")
        
        # Simple glob patterns (e.g., *.csv)
        elif '*' in csv_path:
            csv_files = sorted(glob.glob(csv_path))
            if not csv_files:
                logger.error(f"No files found matching pattern: {csv_path}")
                raise FileNotFoundError(f"No files found matching pattern: {csv_path}")
            newest_csv = csv_files[-1]  # Use most recent
            logger.info(f"Using most recent file matching pattern: {newest_csv}")
            return self._load_csv_file(newest_csv)
        
        # Direct file path
        else:
            if not path.exists():
                logger.error(f"CSV file not found: {path}")
                raise FileNotFoundError(f"CSV file not found: {path}")
            logger.info(f"Using specified CSV file path: {path}")
            return self._load_csv_file(str(path))

    def _load_csv_file(self, csv_path: str) -> List[Dict[str, str]]:
        """
        Load data from a CSV file.
        
        Args:
            csv_path: Path to the CSV file
            
        Returns:
            List of dictionaries containing the CSV data
        """
        try:
            with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                data = [row for row in reader]
                logger.info(f"Read {len(data)} rows from {csv_path}")
                return data
        except Exception as e:
            logger.error(f"Error reading CSV file {csv_path}: {str(e)}")
            raise
    
    def create_output_directory(self) -> str:
        """
        Create output directory for generated emails.
        
        Returns:
            Path to the output directory
        """
        output_dir = Path(self.config["paths"]["writer"]["output"])
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create a 'contacts' subfolder for email files
        contacts_dir = output_dir / "contacts"
        contacts_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Using output directory: {output_dir}")
        logger.info(f"Email files will be saved in: {contacts_dir}")
        return str(contacts_dir)
    
    def save_email_to_file(self, email_text: str, contact_data: Dict[str, str], output_dir: str) -> str:
        """
        Save generated email to a file.
        
        Args:
            email_text: Generated email text
            contact_data: Contact data used to generate the email
            output_dir: Directory to save the email file
            
        Returns:
            Path to the saved email file
        """
        # Create a filename based on contact information
        first_name = contact_data.get("person_first_name", "unknown")
        last_name = contact_data.get("person_last_name", "unknown")
        company = contact_data.get("company_name", "unknown")
        
        # Clean up filename components
        first_name = ''.join(c for c in first_name if c.isalnum())
        last_name = ''.join(c for c in last_name if c.isalnum())
        company = ''.join(c for c in company if c.isalnum())
        
        filename = f"{first_name}_{last_name}_{company}_{random.randint(1000, 9999)}.txt"
        file_path = os.path.join(output_dir, filename)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(email_text)
        
        logger.info(f"Saved email to {file_path}")
        return file_path
    
    def save_results_csv(self, results: List[Dict[str, Any]], output_dir: str) -> str:
        """
        Save results to a CSV file.
        
        Args:
            results: List of result dictionaries
            output_dir: Directory to save the CSV file
            
        Returns:
            Path to the saved CSV file
        """
        if not results:
            logger.warning("No results to save to CSV")
            return ""
        
        # Make sure we're saving to the main output directory, not the contacts subfolder
        main_output_dir = self.output_dir
        
        # Create CSV file path
        csv_path = os.path.join(main_output_dir, "output.csv")
        
        # Check if the file exists to determine if we need to write headers
        file_exists = Path(csv_path).exists()
        
        if file_exists:
            # If file exists, read the header to maintain column order
            with open(csv_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                existing_fieldnames = next(reader)  # Get existing header row
                
            # Get all columns from the results
            all_columns = set()
            for result in results:
                all_columns.update(result.keys())
                
            # Add any new columns not in the existing headers
            fieldnames = existing_fieldnames.copy()
            new_columns = [col for col in all_columns if col not in fieldnames]
            if new_columns:
                # Append new columns at the end (no need to sort them)
                fieldnames.extend(new_columns)
                logger.debug(f"Added {len(new_columns)} new columns to existing CSV")
        else:
            # If file doesn't exist, use the first result to determine all field names
            fieldnames = list(results[0].keys())
            
            # Check if any other results have fields not in the first result
            for result in results[1:]:
                for key in result.keys():
                    if key not in fieldnames:
                        fieldnames.append(key)
                        
            logger.debug(f"Created new CSV with {len(fieldnames)} columns")
        
        # Write results to CSV
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        logger.info(f"Saved results to {csv_path}")
        return csv_path
    
    def process_contacts(self) -> List[Dict[str, Any]]:
        """
        Process contacts and generate emails using spintax templates.
        
        Returns:
            List of dictionaries containing contact data and generated emails
        """
        start_time = time.time()
        logger.info("Starting email writing process")
        
        # Read input data FIRST - before creating output directory
        input_path = self.config["paths"]["writer"]["input"]
        try:
            contacts = self.read_csv_data(input_path)
        except Exception as e:
            logger.error(f"Failed to read input data: {str(e)}")
            return []
        
        # Create output directory AFTER reading input
        contacts_dir = self.create_output_directory()
        # Store the main output directory for use in execute() and save_results_csv
        self.output_dir = str(Path(contacts_dir).parent)
        
        # Get processing range
        start_row = self.config["processing"]["start_row"]
        end_row = min(self.config["processing"]["end_row"] or len(contacts), len(contacts))
        
        if start_row >= len(contacts):
            logger.warning(f"Start row {start_row} is beyond the number of contacts {len(contacts)}")
            return []
        
        if end_row <= start_row:
            logger.warning(f"End row {end_row} is not greater than start row {start_row}")
            return []
        
        # Filter contacts based on start and end row
        contacts_to_process = contacts[start_row:end_row]
        logger.info(f"Processing contacts from row {start_row} to {end_row-1} (total: {len(contacts_to_process)})")
        
        results = []
        
        # Process each contact
        for i, contact in enumerate(contacts_to_process):
            contact_number = start_row + i + 1  # 1-based row number for display
            try:
                logger.info(f"Processing contact {contact_number}/{end_row} - {contact.get('person_first_name', '')} {contact.get('person_last_name', '')}")
                
                # Generate email using spintax template
                email_text = process_spintax(self.spintax_template, contact)
                
                # Save email to file
                email_path = self.save_email_to_file(email_text, contact, contacts_dir)
                
                # Add result to list
                result = contact.copy()
                
                # Get the prefix to use for column names
                prefix = self.csv_column_prefix
                
                # Use prefixed column names if prefix is provided, otherwise use double underscore format
                if prefix:
                    result[f"writer_{prefix}_email_example"] = email_text
                    result[f"writer_{prefix}_email_file_path"] = email_path
                else:
                    result["writer__email_example"] = email_text
                    result["writer__email_file_path"] = email_path
                    
                results.append(result)
                
                logger.info(f"Successfully generated email for contact {contact_number}")
                
            except Exception as e:
                logger.error(f"Error processing contact {contact_number}: {str(e)}")
                # Add error to results
                result = contact.copy()
                result['error'] = str(e)
                results.append(result)
        
        # Save results to CSV
        self.save_results_csv(results, contacts_dir)
        
        # Log summary
        end_time = time.time()
        duration = end_time - start_time
        success_count = sum(1 for r in results if 'error' not in r)
        error_count = len(results) - success_count
        
        logger.info(f"Email writing completed in {duration:.2f} seconds")
        logger.info(f"Processed {len(results)} contacts: {success_count} successes, {error_count} errors")
        
        return results
        
    def execute(self) -> Dict[str, Any]:
        """
        Executes the email writer process and returns results.
        
        This is the standardized entry point called by the orchestrator.
        
        Returns:
            Dict containing output CSV path and metrics.
        """
        logger.info("Executing Email Writer Agent")
        
        # Initialize output_dir from config before processing
        self.output_dir = str(Path(self.config["paths"]["writer"]["output"]))
        
        # Process contacts
        results = self.process_contacts()
        
        # Return a dictionary with the output CSV path and relevant metrics
        return {
            "output_csv": str(Path(self.output_dir) / "output.csv"),
            "processed_count": len(results) if results else 0
        }