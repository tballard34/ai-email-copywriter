import os
import glob
import csv
import sys
from typing import Dict, List, Set, Tuple


def get_csv_headers(csv_path: str) -> List[str]:
    """
    Extract headers (first row) from a CSV file.
    
    Args:
        csv_path: Path to the CSV file
        
    Returns:
        List of header names in order
    """
    try:
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            headers = next(reader)  # Get the first row as headers
            return headers
    except Exception as e:
        print(f"Error reading {csv_path}: {e}")
        return []


def check_csv_headers(directory_path: str) -> Tuple[bool, Dict[str, List[str]]]:
    """
    Check if all CSV files in the directory have identical headers in the same order.
    
    Args:
        directory_path: Path to the directory containing CSV files
        
    Returns:
        Tuple of (are_all_headers_identical, dictionary of {file_path: headers})
    """
    # Get all CSV files in the directory
    csv_files = glob.glob(os.path.join(directory_path, "*.csv"))
    
    if not csv_files:
        print(f"No CSV files found in {directory_path}")
        return True, {}
    
    # Dictionary to store headers for each file
    headers_by_file = {}
    
    # Get the headers from the first file to use as reference
    reference_file = csv_files[0]
    reference_headers = get_csv_headers(reference_file)
    headers_by_file[reference_file] = reference_headers
    
    # Check all other files against the reference
    all_headers_identical = True
    
    for csv_file in csv_files[1:]:
        headers = get_csv_headers(csv_file)
        headers_by_file[csv_file] = headers
        
        if headers != reference_headers:
            all_headers_identical = False
    
    return all_headers_identical, headers_by_file


def report_header_differences(headers_by_file: Dict[str, List[str]]) -> None:
    """
    Print a report of header differences between files.
    
    Args:
        headers_by_file: Dictionary of {file_path: headers}
    """
    # Collect all unique headers across files
    all_headers = set()
    for headers in headers_by_file.values():
        all_headers.update(headers)
    
    # Get a reference file and its headers
    files = list(headers_by_file.keys())
    reference_file = files[0]
    reference_headers = headers_by_file[reference_file]
    
    print(f"\nReference file: {os.path.basename(reference_file)}")
    print(f"Reference headers: {reference_headers}")
    print("\nDifferences found:")
    
    # For each file, compare against the reference
    for file_path, headers in headers_by_file.items():
        if file_path == reference_file:
            continue
            
        if headers != reference_headers:
            file_name = os.path.basename(file_path)
            print(f"\nFile: {file_name}")
            
            # Missing headers
            missing = [h for h in reference_headers if h not in headers]
            if missing:
                print(f"  Missing headers: {missing}")
            
            # Extra headers
            extra = [h for h in headers if h not in reference_headers]
            if extra:
                print(f"  Extra headers: {extra}")
                
            # Order differences
            if set(headers) == set(reference_headers) and headers != reference_headers:
                print("  Headers are the same but in different order:")
                for i, (ref_h, h) in enumerate(zip(reference_headers, headers)):
                    if ref_h != h:
                        print(f"    Position {i}: '{ref_h}' vs '{h}'")


def main():
    # Directory path containing the CSV files
    directory_path = "input_research/cam-2/standard/"
    
    print(f"Checking CSV headers in: {directory_path}")
    
    # Check headers in all CSV files
    all_identical, headers_by_file = check_csv_headers(directory_path)
    
    if all_identical:
        print("\nSUCCESS: All CSV files have identical headers in the same order.")
        # Print the common headers
        if headers_by_file:
            first_file = list(headers_by_file.keys())[0]
            print(f"\nHeaders for all files: {headers_by_file[first_file]}")
    else:
        print("\nWARNING: Not all CSV files have identical headers.")
        report_header_differences(headers_by_file)


if __name__ == "__main__":
    main()
