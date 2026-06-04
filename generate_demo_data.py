import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set random seed for beautiful, consistent demo trends
np.random.seed(42)

# Generate a continuous timeline across your target 8 quarters (Q3-24 to Q2-26)
start_date = datetime(2024, 7, 1)
date_list = [start_date + timedelta(days=int(i)) for i in np.linspace(0, 720, 100)]

print("📦 Generating premium enterprise demo datasets...")

# -----------------------------------------------------------------------------
# 1. SALES DEMO DATA
# -----------------------------------------------------------------------------
sales_data = {
    "Transaction_Date": date_list,
    "Gross_Revenue": np.random.randint(8000, 25000, size=100),
    "CAC_Spend": np.random.randint(120, 250, size=100),
    "Order_Value": np.random.randint(150, 600, size=100),
    "Region": np.random.choice(["North America", "EMEA", "APAC", "LATAM"], size=100, p=[0.4, 0.3, 0.2, 0.1]),
    "Segment": np.random.choice(["Enterprise SaaS", "Professional Services", "API Add-ons"], size=100, p=[0.5, 0.3, 0.2])
}
# Inject a visible upward growth trend for the line chart demo
df_sales = pd.DataFrame(sales_data)
df_sales["Gross_Revenue"] = df_sales["Gross_Revenue"] * np.linspace(1.0, 1.8, 100)
df_sales.to_excel("demo_sales_data.xlsx", index=False)
print("✅ Created: 'demo_sales_data.xlsx'")

# -----------------------------------------------------------------------------
# 2. MARKETING DEMO DATA
# -----------------------------------------------------------------------------
marketing_data = {
    "Campaign_Date": date_list,
    "Ad_Spend": np.random.randint(2000, 15000, size=100),
    "Conversions": np.random.randint(200, 3500, size=100),
    "ROAS": np.random.uniform(1.8, 5.5, size=100),
    "Channel": np.random.choice(["Paid Search", "Paid Social", "Programmatic", "Affiliate"], size=100, p=[0.4, 0.3, 0.2, 0.1])
}
# Inject an optimization trend (higher ROAS over time)
df_marketing = pd.DataFrame(marketing_data)
df_marketing["ROAS"] = df_marketing["ROAS"] * np.linspace(1.0, 1.4, 100)
df_marketing.to_excel("demo_marketing_data.xlsx", index=False)
print("✅ Created: 'demo_marketing_data.xlsx'")

# -----------------------------------------------------------------------------
# 3. HR DEMO DATA
# -----------------------------------------------------------------------------
hr_data = {
    "Snapshot_Date": date_list,
    "Headcount": np.random.randint(180, 240, size=100),
    "Base_Salaries": np.random.randint(65000, 145000, size=100),
    "Hiring_Days": np.random.randint(18, 50, size=100),
    "Department": np.random.choice(["Engineering", "Product", "Sales", "G&A"], size=100, p=[0.35, 0.25, 0.25, 0.15]),
    "Attrition": np.random.choice([0, 1], size=100, p=[0.91, 0.09])
}
# Inject scaling headcount expansion over time
df_hr = pd.DataFrame(hr_data)
df_hr["Headcount"] = df_hr["Headcount"] + np.arange(100)
df_hr.to_excel("demo_hr_data.xlsx", index=False)
print("✅ Created: 'demo_hr_data.xlsx'")

print("\n🚀 All files ready! Drop them into InsightBox to see the color themes and filters execute.")