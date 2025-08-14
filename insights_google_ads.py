import pandas as pd
import numpy as np
from datetime import datetime

# Load CSV
df = pd.read_csv("GoogleAds_DataAnalytics_Sales_Uncleaned_1.csv")

# ----------------------------
# 1. Remove currency symbols & convert to float
# ----------------------------
for col in ["Cost", "Sale_Amount"]:
    df[col] = df[col].replace('[\$,₹,]', '', regex=True).astype(float)

# ----------------------------
# 2. Standardize column names (remove spaces, lower case)
# ----------------------------
df.columns = df.columns.str.strip().str.replace(" ", "_").str.upper()
print(df.columns)
# ----------------------------
# 3. Handle inconsistent date formats
# ----------------------------
def parse_mixed_dates(x):
    try:
        # If it's a number (Excel serial date)
        if isinstance(x, (int, float)) and not pd.isna(x):
            return pd.to_datetime('1899-12-30') + pd.to_timedelta(int(x), unit='D')
        # If it's a string with hidden spaces or weird dashes
        if isinstance(x, str):
            x = x.strip().replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
            return pd.to_datetime(x, dayfirst=True, errors='coerce')
        return pd.NaT
    except:
        return pd.NaT

if "AD_DATE" in df.columns:
    df["AD_DATE"] = df["AD_DATE"].apply(parse_mixed_dates)

print(df[["AD_DATE"]])
# ----------------------------
# 4. Fix spelling errors in campaign_name & keyword
# (basic dictionary-based correction)
# ----------------------------
corrections = {
    "ANALITICS": "ANALYTICS",
    "ANAYTICS": "ANALYTICS",
    "ANLYTICS": "ANALYTICS",
    "CORSE": "COURSE",
    "ANALYTCIS": "ANALYTICS",
    "HYDERBAD": "HYDERABAD", 
    "HYDREBAD": "HYDERABAD",
    "DATAANALYTICSCOURSE": "DATA ANALYTICS COURSE"
}

for col in ["CAMPAIGN_NAME", "KEYWORD", "LOCATION"]:
    for wrong, right in corrections.items():
        df[col] = df[col].str.replace(wrong, right, case=False, regex=True)

# ----------------------------
# 5. Standardize text casing for categorical fields
# ----------------------------
cat_cols = ["CAMPAIGN_NAME", "LOCATION", "DEVICE", "KEYWORD"]
for col in cat_cols:
    df[col] = df[col].str.strip().str.upper()

# ----------------------------
# 6. Remove duplicate rows
# ----------------------------
df.drop_duplicates(inplace=True)

# ----------------------------
# 7. Handle missing values
# ----------------------------
# Fill missing conversion rate
if "CONVERSION_RATE" in df.columns:
    df["CONVERSION_RATE"] = df["CONVERSION_RATE"].fillna(df["CONVERSIONS"] / df["CLICKS"])

# Fill missing numerical values with median
num_cols = df.select_dtypes(include=[np.number]).columns
for col in num_cols:
    df[col] = df[col].fillna(df[col].median())

# Fill missing categorical values with mode
for col in df.select_dtypes(include=["object"]).columns:
    df[col] = df[col].fillna(df[col].mode()[0])

# ----------------------------
# 8. Calculate key metrics
# ----------------------------
df["CPC"] = df["COST"] / df["CLICKS"]  # Cost per click
df["CPA"] = df["COST"] / df["CONVERSIONS"]  # Cost per acquisition
df["ROI"] = (df["SALE_AMOUNT"] - df["COST"]) / df["COST"]  # Return on investment

# ----------------------------
# 9. Save cleaned dataset
# ----------------------------
df.to_csv("ads_data_cleaned.csv", index=False)

print("Data cleaned and saved as ads_data_cleaned.csv")
print(df.head())
