import os
import pandas as pd
import glob
from pathlib import Path

# Path to the directory containing CSV files
csv_dir = "outputs/cam-2/"

# Find all CSV files
csv_files = glob.glob(os.path.join(csv_dir, "*.csv"))

if not csv_files:
    print(f"No CSV files found in {csv_dir}")
    exit(1)

print(f"Found {len(csv_files)} CSV files in {csv_dir}")

# Count rows in each CSV file
total_rows = 0
file_row_counts = {}

for file in csv_files:
    filename = os.path.basename(file)
    # Read the CSV file
    df = pd.read_csv(file)
    row_count = len(df)
    # Store the row count
    file_row_counts[filename] = row_count
    total_rows += row_count
    print(f"{filename}: {row_count} rows")

print(f"\nTotal rows across all CSV files: {total_rows}")

# Combine all CSV files
print(f"\nCombining all CSV files...")
combined_df = pd.concat([pd.read_csv(file) for file in csv_files], ignore_index=True)

# Verify the row count
combined_row_count = len(combined_df)
print(f"Combined CSV has {combined_row_count} rows")

if combined_row_count == total_rows:
    print("✅ Row count verification successful!")
else:
    print(f"❌ Row count verification failed! Combined CSV has {combined_row_count} rows but expected {total_rows} rows.")

# Save the combined CSV
output_path = "outputs/combined_cam2.csv"
combined_df.to_csv(output_path, index=False)
print(f"\nCombined CSV saved to {output_path}")
