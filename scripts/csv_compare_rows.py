#!/usr/bin/env python3
import os
import glob
import pandas as pd
import re

def get_matching_files():
    """Get matching files between input and output directories."""
    input_path = "input_research/cam-2/standard/"
    output_path = "outputs/cam-2/"
    
    input_files = glob.glob(os.path.join(input_path, "*.csv"))
    
    matches = []
    
    for input_file in input_files:
        input_filename = os.path.basename(input_file)
        # Extract base name without extension
        base_name = os.path.splitext(input_filename)[0]
        
        # Look for corresponding output file
        expected_output_filename = f"{base_name}_output.csv"
        output_file = os.path.join(output_path, expected_output_filename)
        
        if os.path.exists(output_file):
            matches.append((input_file, output_file))
        else:
            print(f"No matching output file for {input_filename}")
    
    return matches

def compare_csvs(input_file, output_file):
    """Compare row counts between two CSV files."""
    try:
        input_df = pd.read_csv(input_file)
        output_df = pd.read_csv(output_file)
        
        input_rows = len(input_df)
        output_rows = len(output_df)
        
        if input_rows != output_rows:
            status = "DIFFERENT"
            details = f"Row count mismatch: input={input_rows}, output={output_rows}"
            return status, details
        else:
            return "MATCH", "Row counts match"
    
    except Exception as e:
        return "ERROR", str(e)

def main():
    matching_files = get_matching_files()
    
    if not matching_files:
        print("No matching file pairs found")
        return
    
    print(f"Found {len(matching_files)} file pairs to compare")
    print("-" * 80)
    
    needs_rerun = []
    
    for input_file, output_file in matching_files:
        status, details = compare_csvs(input_file, output_file)
        
        input_filename = os.path.basename(input_file)
        output_filename = os.path.basename(output_file)
        
        print(f"Comparing: {input_filename} vs {output_filename}")
        print(f"Status: {status}")
        print(f"Details: {details}")
        print("-" * 80)
        
        if status != "MATCH":
            needs_rerun.append((input_filename, output_filename, details))
    
    if needs_rerun:
        print("\nFiles that need to be rerun:")
        for input_file, output_file, reason in needs_rerun:
            print(f"- {input_file} -> {output_file}")
            print(f"  Reason: {reason}")
    else:
        print("\nAll files match in row count!")

if __name__ == "__main__":
    main()
