"""
Yuva Week 1 - Logistics Data Collection and Cleaning
Keep this script and the source CSV in the same folder.
Install: pip install pandas
Run: python clean_logistics_data.py
"""
import pandas as pd

INPUT_FILE = "SCMS_Delivery_History_Dataset.csv"
OUTPUT_FILE = "SCMS_Cleaned_Dataset.csv"

df = pd.read_csv(INPUT_FILE, encoding_errors="replace")
print("Original shape:", df.shape)
df = df.drop_duplicates().copy()

# Trim extra spaces from text
for col in df.select_dtypes(include=["object"]).columns:
    df[col] = df[col].astype("string").str.strip()

# Convert weight and freight to numbers; retain descriptive entries in note columns
weight_col = "Weight (Kilograms)"
freight_col = "Freight Cost (USD)"
df["Weight Note"] = df[weight_col].where(
    pd.to_numeric(df[weight_col], errors="coerce").isna() & df[weight_col].notna()
)
df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce")
df["Freight Cost Note"] = df[freight_col].where(
    pd.to_numeric(df[freight_col], errors="coerce").isna() & df[freight_col].notna()
)
df[freight_col] = pd.to_numeric(df[freight_col], errors="coerce")

# Standardize dates and preserve original non-date text in separate note columns
date_cols = [
    "PQ First Sent to Client Date",
    "PO Sent to Vendor Date",
    "Scheduled Delivery Date",
    "Delivered to Client Date",
    "Delivery Recorded Date",
]
for col in date_cols:
    original = df[col].copy()
    parsed = pd.to_datetime(original, errors="coerce")
    df[col + " Note"] = original.where(parsed.isna() & original.notna())
    df[col] = parsed.dt.strftime("%Y-%m-%d").fillna("Not available")

# Fill missing text fields transparently. Do not invent numeric values.
for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].fillna("Unknown")
df["Dosage"] = df["Dosage"].replace("Unknown", "Not specified")

# Positive delay = late; zero = on time; negative = early
scheduled = pd.to_datetime(df["Scheduled Delivery Date"], errors="coerce")
delivered = pd.to_datetime(df["Delivered to Client Date"], errors="coerce")
df["Delivery Delay (Days)"] = (delivered - scheduled).dt.days

df.to_csv(OUTPUT_FILE, index=False)
print("Cleaned shape:", df.shape)
print("Saved:", OUTPUT_FILE)
print("Remaining missing numeric cells:", int(df.isna().sum().sum()))
