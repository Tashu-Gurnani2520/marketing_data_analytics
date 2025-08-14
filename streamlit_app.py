import streamlit as st
import pandas as pd
import plotly.express as px

# ---- Load cleaned data ----
df = pd.read_csv("ads_data_cleaned.csv")

# ---- Metrics Calculation ----
df["CTR"] = df["CLICKS"] / df["IMPRESSIONS"]  # Click-through rate
df["CPC"] = df["COST"] / df["CLICKS"]         # Cost per click
df["CPA"] = df["COST"] / df["CONVERSIONS"]    # Cost per acquisition
df["ROI"] = (df["SALE_AMOUNT"] - df["COST"]) / df["COST"]  # Return on investment
df["CONVERSION_RATE"] = df["CONVERSIONS"] / df["CLICKS"]   # Conversion rate

# ---- App Title ----
st.title("Google Sales Ads Performance Dashboard")
st.sidebar.markdown("""
### Project Overview
Analyzed Google Ads Sales dataset from Kaggle to uncover actionable insights for **marketing data analysis**, **ad performance optimization**, and **sales growth**.  
Cleaned and preprocessed data, then built an interactive dashboard with live filters and dynamic visualizations.

### Data Preparation
- Standardized date formats & corrected column typos  
- Removed duplicates and handled missing values  
- Converted cost & sales fields to numeric values  
- Normalized text casing in categorical columns  

### Metrics Computed
- CTR (Click-Through Rate)  
- CPC (Cost Per Click)  
- CPA (Cost Per Acquisition)  
- ROI (Return on Investment)  
- Conversion Rate  

### Tech Stack
Python • Pandas • Plotly • Streamlit
""")

# ---- Filters ----
DEVICEs = st.multiselect("Select DEVICE(s):", df["DEVICE"].unique(), default=df["DEVICE"].unique())
KEYWORDs = st.multiselect("Select KEYWORD(s):", df["KEYWORD"].unique(), default=df["KEYWORD"].unique())

df_filtered = df[df["DEVICE"].isin(DEVICEs) & df["KEYWORD"].isin(KEYWORDs)]

# ---- KPIs ----
total_clicks = int(df_filtered["CLICKS"].sum())
total_cost = df_filtered["COST"].sum()
total_sales = df_filtered["SALE_AMOUNT"].sum()
avg_roi = df_filtered["ROI"].mean() * 100
avg_ctr = df_filtered["CTR"].mean() * 100
avg_cpc = df_filtered["CPC"].mean()
avg_cpa = df_filtered["CPA"].mean()

# First row (3 metrics)
col1, col2, col3 = st.columns(3)
col1.metric("Total Clicks", f"{total_clicks:,}")
col2.metric("Total Cost", f"${total_cost:,.2f}")
col3.metric("Total Sales", f"${total_sales:,.2f}")

# Second row (4 metrics)
col4, col5, col6, col7 = st.columns(4)
col4.metric("Avg ROI", f"{avg_roi:.2f}%")
col5.metric("Avg CTR", f"{avg_ctr:.2f}%")
col6.metric("Avg CPC", f"${avg_cpc:.2f}")
col7.metric("Avg CPA", f"${avg_cpa:.2f}")

# ---- Chart 1: Top 5 Campaigns by ROI ----
st.subheader("Top 5 Campaigns by ROI")
top_campaigns = (
    df_filtered.groupby("CAMPAIGN_NAME")["ROI"]
    .mean()
    .reset_index()
    .sort_values(by="ROI", ascending=False)
    .head(5)
)
fig1 = px.bar(top_campaigns, x="CAMPAIGN_NAME", y="ROI", text=top_campaigns["ROI"].round(2))
st.plotly_chart(fig1)

# ---- Chart 2: ROI by DEVICE ----
st.subheader("ROI by Device")
roi_device = df_filtered.groupby("DEVICE")["ROI"].mean().reset_index()
roi_device["ROI"] = roi_device["ROI"].round(2)
fig2 = px.bar(roi_device, x="DEVICE", y="ROI", text="ROI")
st.plotly_chart(fig2)

# ---- Chart 3: CTR vs. Conversion Rate grouped by Campaign ----
st.subheader("CTR vs. Conversion Rate (Grouped by Campaign)")
fig3 = px.scatter(
    df_filtered,
    x="CTR",
    y="CONVERSION_RATE",
    size="CLICKS",
    color="CAMPAIGN_NAME",
    hover_data=["DEVICE", "KEYWORD"],
)
st.plotly_chart(fig3)

# ---- Insights ----
st.subheader("Summary of Findings")
top_device = df_filtered.groupby("DEVICE")["ROI"].mean().idxmax()
top_device_roi = df_filtered.groupby("DEVICE")["ROI"].mean().max()

st.markdown(f"""
- **Highest ROI Device:** {top_device} with ROI of {top_device_roi*100:.2f}%  
- For every 1 dollar spent, approximately  {(df_filtered['SALE_AMOUNT'].sum()/df_filtered['COST'].sum()):.2f} dollars is returned — a strong profitability indicator.
- **Average CPC:** ${df_filtered["CPC"].mean():.2f} — cost to get a click.  
- **Average CPA:** ${df_filtered["CPA"].mean():.2f} — cost to get a paying customer.  
- **CTR vs. Conversion Rate Insight:** Ads with **lower CTR tend to have higher conversion rates** — these may represent niche but high-intent clicks which are worth prioritizing.  
- **Recommendation:** Continue investing in high-ROI campaigns & devices, and focus on high-intent ads even if CTR is low.
""")