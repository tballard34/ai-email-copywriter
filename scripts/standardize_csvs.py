import os
import csv
import pandas as pd
from pathlib import Path
import re

# Define the standard column order we want in our output
STANDARD_COLUMNS = [
    "send_to_email",
    "personal_apollo_email",
    "person_first_name",
    "person_last_name",
    "person_full_name",
    "job_title",
    "person_linkedin",
    "company_name",
    "person_city_state",
    "company_num_employees",
    "company_industry",
    "company_keywords_1",
    "company_keywords_2",
    "company_link_1",
    "company_link_2",
    "company_link_3",
    "company_city",
    "company_state",
    "company_country",
    "company_link_4"
]

def clean_column_headers(headers):
    """Clean column headers by removing BOM and other special characters."""
    cleaned_headers = []
    for header in headers:
        # Remove BOM if present (appears as \ufeff at the start)
        if header.startswith('\ufeff'):
            header = header[1:]
        # Remove any other non-standard characters that might appear
        header = re.sub(r'[^\w_]', '', header)
        cleaned_headers.append(header)
    return cleaned_headers

def verify_columns(directory_path):
    """Check if all CSVs have all required columns."""
    csv_files = list(Path(directory_path).glob('*.csv'))
    print(f"Found {len(csv_files)} CSV files in {directory_path}")
    
    all_columns_present = True
    for csv_file in csv_files:
        # Read just the headers
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            try:
                headers = next(reader)
                # Clean headers to handle BOM and other special chars
                cleaned_headers = clean_column_headers(headers)
                
                # Check if there's a column that looks like "send_to_email" with possible extra chars
                send_to_email_found = False
                for header in headers:
                    if 'send_to_email' in header.lower() or 'send_2_email' in header.lower():
                        send_to_email_found = True
                        print(f"Found probable send_to_email column in {csv_file.name}: '{header}'")
                        break
                
            except StopIteration:
                print(f"Warning: {csv_file.name} appears to be empty.")
                continue
        
        missing_columns = [col for col in STANDARD_COLUMNS if col not in cleaned_headers]
        
        if missing_columns:
            print(f"File {csv_file.name} is missing these columns: {', '.join(missing_columns)}")
            if 'send_to_email' in missing_columns and send_to_email_found:
                print(f"  Note: A similar 'send_to_email' column was found but with different formatting")
            all_columns_present = False
    
    return all_columns_present

def standardize_csv(input_file, output_dir):
    """Standardize a single CSV file based on the defined column order."""
    # Read CSV into pandas DataFrame
    try:
        # Try reading with automatic encoding detection
        df = pd.read_csv(input_file)
    except UnicodeDecodeError:
        # If that fails, try explicit UTF-8 with BOM handling
        df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    # Check column names for BOM or other special characters and clean them
    original_columns = df.columns.tolist()
    clean_columns = clean_column_headers(original_columns)
    rename_dict = {original: clean for original, clean in zip(original_columns, clean_columns)}
    df = df.rename(columns=rename_dict)
    
    # Special handling for send_to_email variations
    for col in df.columns:
        if 'send_to_email' in col.lower() or 'send_2_email' in col.lower():
            # If we find a similar column, rename it to our standard name
            if col != 'send_to_email':
                df = df.rename(columns={col: 'send_to_email'})
                print(f"Renamed column '{col}' to 'send_to_email'")
    
    # Check for missing columns - add them if they don't exist
    for column in STANDARD_COLUMNS:
        if column not in df.columns:
            df[column] = ""
    
    # Select only the standard columns in the specified order
    df = df[STANDARD_COLUMNS]
    
    # Convert company_num_employees to integers, handling empty values and non-numeric data
    if 'company_num_employees' in df.columns:
        # First convert to numeric, coercing errors to NaN
        df['company_num_employees'] = pd.to_numeric(df['company_num_employees'], errors='coerce')
        # Then convert to integers (NaN values become empty strings)
        df['company_num_employees'] = df['company_num_employees'].apply(
            lambda x: str(int(x)) if pd.notnull(x) else ''
        )
    
    # Create output file path
    output_file = os.path.join(output_dir, f"standardized_{os.path.basename(input_file)}")
    
    # Write to output file
    df.to_csv(output_file, index=False, encoding='utf-8')
    print(f"Standardized {os.path.basename(input_file)} -> {os.path.basename(output_file)}")
    
    return output_file

def main():
    input_dir = 'input_research/cam-2/non-standard'
    output_dir = 'output_research/cam-2'
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # First verify that all columns are present in all CSVs
    all_columns_present = verify_columns(input_dir)
    
    if not all_columns_present:
        print("Warning: Some CSV files are missing required columns. They will be filled with empty values.")
    
    # Process each CSV file in the directory
    csv_files = list(Path(input_dir).glob('*.csv'))
    for csv_file in csv_files:
        standardize_csv(csv_file, output_dir)
    
    print(f"Standardization complete. {len(csv_files)} files processed.")

if __name__ == "__main__":
    main()
