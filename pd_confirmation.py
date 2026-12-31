"""Confirm with pandas how many duplicate admissions are in the dataset.

upload.py treats rows with the same name, dates and bill as duplicates.
This script checks that rule against the original CSV.

Run with: python pd_confirmation.py path/to/healthcare_dataset.csv
"""
import sys

import pandas as pd

if len(sys.argv) != 2:
    sys.exit("Usage: python pd_confirmation.py path/to/healthcare_dataset.csv")

df = pd.read_csv(sys.argv[1])

# Exact copies: every column matches
print("Every column:", df.duplicated().sum())

# Everything except Age
print("Every column except Age:", df.drop(columns=["Age"]).duplicated().sum())

# The rule used in upload.py
key = ["Name", "Date of Admission", "Discharge Date", "Billing Amount"]
print("Name, dates and bill:", df.duplicated(subset=key).sum())

# upload.py rejects negative bills before it checks for duplicates
valid = df[df["Billing Amount"] >= 0]
print("Name, dates and bill (no negative bills):", valid.duplicated(subset=key).sum())

# Result: 534, 5500, 5500, 5488
# The 5,500 duplicates match on all 14 other columns, including doctor, hospital
# and room number, so they are the same admission even when the age differs.
