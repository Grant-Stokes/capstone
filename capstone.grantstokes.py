"""
ISM2411 Capstone — [Retail Store Sales] Analysis
Author: [Grant Stokes]
Date:   [12/3/2026]

Business Questions:
  1. [Which category drives the most revenue, and is it the same in every region?]
  2. [What are the monthly sales trends, and are there seasonal patterns?]
  3. [Do Corporate customers place bigger orders than Consumers?]

AI Disclosure: [What, if anything, you used AI for]
Used Gimmini for helping with github , also used it to help write the pdf by giving me a template to 
go off and and deal with trial and error issue i was having with the 3rd question and the x-axis being 
to compressed as well as getting help with the key and the different colors, all code besides 3 lines was written
by hand while also using the VS code suggestions. 
"""

import pandas as pd
import matplotlib.pyplot as plt 
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_retail.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: cannot attribute revenue without an order date
df = df.dropna(subset=["order_date"])

# Parse order_date — coerce bad dates to NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Fix unit_price: strip "$" and ",", convert to float
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False).astype(float)

# Exclude returns (negative unit_price)
# Reason: question focuses on forward sales; returns analyzed separately
df = df[df["unit_price"] >= 0]

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["quantity_sold"] != 9999]

# Fill missing quantity_sold with median (low %, aggregate impact minimal)
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix category typos: case and spaces first, then the misspellings
# that value_counts() shows
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# Remove duplicates
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# [Do Corporate customers place bigger orders than Consumers?]
corporate_mean=df[df["customer_segment"] == "Corporate"]["quantity_sold"].mean()
consumer_mean=df[df["customer_segment"] == "Consumer"]["quantity_sold"].mean()
plt.title("Corporate vs Consumer Order Size")
plt.xlabel("Customer Type")
plt.ylabel("Average Quantity Sold")
plt.bar(["Corporate", "Consumer"], [corporate_mean, consumer_mean])
plt.tight_layout()
plt.savefig("charts/consumer_corporate.png", dpi=150, bbox_inches="tight")
plt.show() 

# Corporate customers tend to place larger orders than Consumer customers.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# [What are the monthly sales trends, and are there seasonal patterns?]
monthly_sales = df.groupby("month")["revenue"].sum()
each_month_sales = df.groupby("month")["revenue"].sum().reset_index()
plt.title("Monthly Sales Trends")
plt.xlabel("Month")
plt.ylabel("Monthly Revenue")
plt.bar(each_month_sales["month"], each_month_sales["revenue"])
plt.tight_layout()
plt.savefig("charts/monthly_sales.png", dpi=150, bbox_inches="tight")
plt.show()
#monthly sales do not show a clear seasonal pattern, however we see increased sales in the months of November and December, which could be attributed to holiday shopping.
# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# [Which category drives the most revenue, and is it the same in every region?]
category_revenue_per_region = df.groupby(["region", "product_category"])["revenue"].sum().unstack()
fig, ax = plt.subplots(figsize=(12, 6))
category_revenue_per_region.plot(kind="bar", ax=ax, rot=0)
plt.title("Revenue by Product Category Across Regions")
plt.xlabel("Region")
plt.ylabel("Total Revenue ($)")
plt.tight_layout()
plt.savefig("charts/category_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
# [The category that drives the most revenue is Electronics, followed by Furniture and Office Supplies. This trend is consistent across all regions.]
# most regions show a similar pattern however the west region has higher revenue in electronics and furniture compared to the other regions. 
# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")