import os
import pandas as pd
import numpy as np

# 1. src/data_loader.py
data_loader_code = """import pandas as pd
import numpy as np
import os
from datetime import datetime

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "raw_transactions.csv")

CATALOG_SPEC = {
    "Consumer Electronics & Mobiles": (12000, 85000),
    "Computing & Laptops": (30000, 120000),
    "Audio & Smart Wearables": (1800, 22000),
    "Men's Fashion & Apparel": (800, 6500),
    "Women's Ethnic & Western": (1100, 9500),
    "Footwear & Sneakers": (1500, 14000),
    "Watches & Fine Jewelry": (3000, 55000),
    "Home Decor & Furniture": (3500, 45000),
    "Kitchen & Appliances": (1200, 18000),
    "Beauty & Personal Care": (450, 6000),
    "Sports & Fitness": (950, 18000),
    "Automotive Accessories": (650, 12000)
}

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Customer_ID", "Product_Category", 
    "Gross_Amount", "Discount_Percent", "Payment_Method", 
    "Order_Status", "Failure_or_Return_Reason", "Customer_Tenure_Months"
]

def generate_enterprise_data(n_records: int = 8500) -> pd.DataFrame:
    np.random.seed(42)
    today_date = datetime.today().strftime("%Y-%m-%d")
    date_range = pd.date_range(start="2023-01-01", end=today_date)
    
    cats = list(CATALOG_SPEC.keys())
    cat_weights = [0.14, 0.12, 0.10, 0.09, 0.10, 0.08, 0.07, 0.07, 0.07, 0.06, 0.05, 0.05]
    chosen_cats = np.random.choice(cats, n_records, p=cat_weights)
    
    order_values = [np.round(np.random.uniform(CATALOG_SPEC[c][0], CATALOG_SPEC[c][1]), 2) for c in chosen_cats]
    payment_methods = ["UPI / Instant Pay", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery (COD)"]
    pay_weights = [0.50, 0.25, 0.12, 0.05, 0.08]
    
    # 88% Settled, 12% Total Leakage
    statuses = ["Delivered & Settled", "Delivered & Settled", "Delivered & Settled", "Customer Return / Refund", "Payment Gateway Failed", "Cancelled by User"]
    status_weights = [0.60, 0.18, 0.10, 0.05, 0.04, 0.03]
    
    assigned_status = np.random.choice(statuses, n_records, p=status_weights)
    assigned_reasons = []
    
    for s in assigned_status:
        if s == "Customer Return / Refund":
            assigned_reasons.append(np.random.choice([
                "Defective / Technical Glitch", "Size / Fit Mismatch",
                "Damaged Package in Transit", "Wrong Item Delivered", "Quality Not as Expected"
            ], p=[0.25, 0.35, 0.15, 0.15, 0.10]))
        elif s == "Payment Gateway Failed":
            assigned_reasons.append(np.random.choice([
                "Bank Server Timeout (3DS Error)", "Insufficient Balance", "OTP Verification Expired"
            ], p=[0.50, 0.30, 0.20]))
        elif s == "Cancelled by User":
            assigned_reasons.append(np.random.choice([
                "Found Cheaper Elsewhere", "Delivery Delayed", "Placed by Mistake"
            ], p=[0.45, 0.35, 0.20]))
        else:
            assigned_reasons.append("Fulfillment Successful")

    data = {
        "Order_ID": [f"ORD-{20230000 + i}" for i in range(1, n_records + 1)],
        "Order_Date": np.random.choice(date_range, n_records),
        "Customer_ID": [f"CUST_{np.random.randint(1000, 4000):04d}" for _ in range(n_records)],
        "Product_Category": chosen_cats,
        "Gross_Amount": order_values,
        "Discount_Percent": np.random.choice([0, 5, 10, 15, 20], n_records, p=[0.35, 0.25, 0.20, 0.12, 0.08]),
        "Payment_Method": np.random.choice(payment_methods, n_records, p=pay_weights),
        "Order_Status": assigned_status,
        "Failure_or_Return_Reason": assigned_reasons,
        "Customer_Tenure_Months": np.random.randint(1, 48, n_records)
    }
    
    df = pd.DataFrame(data)
    os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
    df.to_csv(DATA_PATH, index=False)
    return df

def validate_and_load_data(uploaded_file=None):
    try:
        if uploaded_file is not None:
            df = pd.read_csv(uploaded_file)
            missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
            if missing:
                return None, f"Uploaded CSV missing columns: {', '.join(missing)}"
        elif not os.path.exists(DATA_PATH) or os.path.getsize(DATA_PATH) == 0:
            df = generate_enterprise_data()
        else:
            df = pd.read_csv(DATA_PATH)
        
        df["Order_Date"] = pd.to_datetime(df["Order_Date"])
        df["Gross_Amount"] = pd.to_numeric(df["Gross_Amount"], errors="coerce").fillna(0.0)
        df["Discount_Percent"] = pd.to_numeric(df["Discount_Percent"], errors="coerce").fillna(0.0)
        df["Net_Revenue"] = np.round(df["Gross_Amount"] * (1 - (df["Discount_Percent"] / 100)), 2)
        
        is_leak = df["Order_Status"].isin(["Customer Return / Refund", "Payment Gateway Failed", "Cancelled by User"])
        df["Revenue_Lost"] = np.where(is_leak, df["Net_Revenue"], 0.0)
        return df, None
    except Exception as e:
        return None, str(e)
"""

# 2. src/analytics.py
analytics_code = """import pandas as pd
import numpy as np

def compute_executive_kpis(df: pd.DataFrame) -> dict:
    if df is None or df.empty:
        return {
            "net_revenue": 0.0, "revenue_lost": 0.0, "leakage_rate": 0.0, 
            "avg_order_value": 0.0, "total_orders": 0, "settled_orders": 0, "settlement_ratio": 0.0
        }
        
    settled_df = df[df["Order_Status"] == "Delivered & Settled"]
    net_revenue = float(settled_df["Net_Revenue"].sum()) if not settled_df.empty else 0.0
    revenue_lost = float(df["Revenue_Lost"].sum())
    
    total_potential = net_revenue + revenue_lost
    leakage_rate = (revenue_lost / total_potential * 100) if total_potential > 0 else 0.0
    avg_order_value = float(df["Gross_Amount"].mean()) if not df.empty else 0.0
    total_orders = len(df)
    settled_orders = len(settled_df)
    settlement_ratio = (settled_orders / total_orders * 100) if total_orders > 0 else 0.0
    
    return {
        "net_revenue": net_revenue,
        "revenue_lost": revenue_lost,
        "leakage_rate": leakage_rate,
        "avg_order_value": avg_order_value,
        "total_orders": total_orders,
        "settled_orders": settled_orders,
        "settlement_ratio": settlement_ratio
    }

def get_monthly_revenue_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["Month_Year", "Net_Revenue", "Revenue_Lost"])
    
    temp = df.copy()
    temp["Month_Year"] = temp["Order_Date"].dt.to_period("M").dt.to_timestamp()
    
    monthly = temp.groupby("Month_Year").agg(
        Net_Revenue=("Net_Revenue", lambda x: x[temp.loc[x.index, "Order_Status"] == "Delivered & Settled"].sum()),
        Revenue_Lost=("Revenue_Lost", "sum")
    ).reset_index()
    return monthly

def get_category_risk_profile(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["Product_Category", "Gross_Revenue", "Revenue_Lost", "Settlement_Rate", "Total_Orders"])
        
    cat_summary = df.groupby("Product_Category").agg(
        Total_Orders=("Order_ID", "count"),
        Gross_Revenue=("Gross_Amount", "sum"),
        Revenue_Lost=("Revenue_Lost", "sum"),
        Settled_Orders=("Order_ID", lambda x: (df.loc[x.index, "Order_Status"] == "Delivered & Settled").sum())
    ).reset_index()
    
    cat_summary["Settlement_Rate"] = np.where(
        cat_summary["Total_Orders"] > 0,
        np.round((cat_summary["Settled_Orders"] / cat_summary["Total_Orders"]) * 100, 1),
        0.0
    )
    return cat_summary.sort_values(by="Gross_Revenue", ascending=False)

def get_root_cause_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=["Failure_or_Return_Reason", "Revenue_Lost", "Count"])
        
    leakage_df = df[df["Revenue_Lost"] > 0]
    if leakage_df.empty:
        return pd.DataFrame(columns=["Failure_or_Return_Reason", "Revenue_Lost", "Count"])
        
    return leakage_df.groupby("Failure_or_Return_Reason").agg(
        Revenue_Lost=("Revenue_Lost", "sum"), 
        Count=("Order_ID", "count")
    ).reset_index().sort_values(by="Revenue_Lost", ascending=False)

def compute_rfm_segments(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
        
    settled_df = df[df["Order_Status"] == "Delivered & Settled"]
    if len(settled_df) < 5:
        return pd.DataFrame()
        
    ref_date = df["Order_Date"].max() + pd.Timedelta(days=1)
    rfm = settled_df.groupby("Customer_ID").agg(
        Recency=("Order_Date", lambda x: (ref_date - x.max()).days),
        Frequency=("Order_ID", "count"),
        Monetary=("Net_Revenue", "sum"),
        Tenure=("Customer_Tenure_Months", "mean")
    ).reset_index()
    
    try:
        rfm["Tier"] = pd.qcut(
            rfm["Monetary"].rank(method="first"), 
            q=3, 
            labels=["Bronze Tier", "Silver Tier", "Gold VIP Tier"]
        )
    except Exception:
        rfm["Tier"] = "Standard Tier"
    return rfm
"""

# 3. app.py
app_code = """import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from src.data_loader import validate_and_load_data, REQUIRED_COLUMNS
from src.analytics import (
    compute_executive_kpis,
    get_monthly_revenue_breakdown,
    get_category_risk_profile,
    get_root_cause_breakdown,
    compute_rfm_segments
)

# Page Configuration
st.set_page_config(
    page_title="E-Commerce Revenue Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# DrivenData Clean Editorial Theme (CSS)
st.markdown(\"\"\"
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #FFFFFF !important;
        color: #1E293B !important;
    }
    
    /* Force Sidebar to Clean Light Slate Theme */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] * {
        color: #0F2D4A !important;
    }

    /* DrivenData Top Navbar Header */
    .top-navbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 2px solid #0F2D4A;
        padding-bottom: 12px;
        margin-bottom: 25px;
    }
    
    .brand-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 32px;
        font-weight: 700;
        color: #0F2D4A;
        letter-spacing: -0.8px;
        margin: 0;
    }
    
    .brand-accent {
        color: #0284C7;
    }
    
    .navbar-tag {
        border: 1px solid #0284C7;
        color: #0284C7;
        background: #F0F9FF;
        padding: 5px 14px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.5px;
    }

    .hero-subtitle {
        font-size: 15px;
        color: #475569;
        margin-top: -12px;
        margin-bottom: 25px;
        line-height: 1.5;
    }

    /* DrivenData Metric Cards */
    .metric-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #0F2D4A;
        border-radius: 6px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        margin-bottom: 15px;
    }
    
    .metric-badge {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.8px;
        color: #0284C7;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    
    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 26px;
        font-weight: 700;
        color: #0F2D4A;
        margin-bottom: 4px;
        white-space: nowrap;
    }
    
    .metric-sub {
        font-size: 12px;
        color: #64748B;
        font-weight: 500;
    }

    /* Category Boxes Grid */
    .category-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 16px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        margin-bottom: 14px;
        height: 100%;
        border-left: 4px solid #0284C7;
    }
    
    .category-name {
        font-size: 14px;
        font-weight: 700;
        color: #0F2D4A;
        margin-bottom: 6px;
    }
    
    .category-rev {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 18px;
        font-weight: 700;
        color: #0F2D4A;
        margin-bottom: 4px;
    }
</style>
\"\"\", unsafe_allow_html=True)

# Top Bar
st.markdown(\"\"\"
<div class='top-navbar'>
    <div class='brand-title'>E-Commerce <span class='brand-accent'>Revenue Analytics</span></div>
    <div class='navbar-tag'>2023 – PRESENT ACTIVE AUDIT</div>
</div>
\"\"\", unsafe_allow_html=True)
st.markdown(\"<div class='hero-subtitle'>Transaction health auditing, order settlement ratios, and customer lifetime value (LTV) cohort analytics.</div>\", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown("### 📁 Data Ingestion")
uploaded_file = st.sidebar.file_uploader("Upload Company CSV", type=["csv"])

sample_template = pd.DataFrame(columns=REQUIRED_COLUMNS)
st.sidebar.download_button(
    label="📄 Download Schema Template",
    data=sample_template.to_csv(index=False).encode('utf-8'),
    file_name="ecommerce_analytics_template.csv",
    mime="text/csv"
)

st.sidebar.divider()

# Load Data
df, err_msg = validate_and_load_data(uploaded_file)
if err_msg:
    st.error(f"⚠️ **Data Notice:** {err_msg}")
    st.stop()

# Sidebar: Time Filter
st.sidebar.markdown("### 🔍 Timeline")
time_preset = st.sidebar.selectbox(
    "Select Period",
    options=[
        "All Data (2023 – Present)",
        "Year 2025",
        "Year 2024",
        "Year 2023",
        "Jan – Mar",
        "Apr – Jun",
        "Jul – Sep",
        "Oct – Dec",
        "Custom Range"
    ]
)

current_year = datetime.today().year
if time_preset == "All Data (2023 – Present)":
    start_date, end_date = pd.to_datetime("2023-01-01"), pd.to_datetime(datetime.today())
elif time_preset == "Year 2025":
    start_date, end_date = pd.to_datetime("2025-01-01"), pd.to_datetime("2025-12-31")
elif time_preset == "Year 2024":
    start_date, end_date = pd.to_datetime("2024-01-01"), pd.to_datetime("2024-12-31")
elif time_preset == "Year 2023":
    start_date, end_date = pd.to_datetime("2023-01-01"), pd.to_datetime("2023-12-31")
elif time_preset == "Jan – Mar":
    start_date, end_date = pd.to_datetime(f"{current_year-1}-01-01"), pd.to_datetime(f"{current_year-1}-03-31")
elif time_preset == "Apr – Jun":
    start_date, end_date = pd.to_datetime(f"{current_year-1}-04-01"), pd.to_datetime(f"{current_year-1}-06-30")
elif time_preset == "Jul – Sep":
    start_date, end_date = pd.to_datetime(f"{current_year-1}-07-01"), pd.to_datetime(f"{current_year-1}-09-30")
elif time_preset == "Oct – Dec":
    start_date, end_date = pd.to_datetime(f"{current_year-1}-10-01"), pd.to_datetime(f"{current_year-1}-12-31")
else:
    min_d = df["Order_Date"].min().to_pydatetime()
    max_d = df["Order_Date"].max().to_pydatetime()
    c_dates = st.sidebar.date_input("Custom Range", value=[min_d, max_d], min_value=min_d, max_value=max_d)
    if len(c_dates) == 2:
        start_date, end_date = pd.to_datetime(c_dates[0]), pd.to_datetime(c_dates[1])
    else:
        start_date, end_date = pd.to_datetime(min_d), pd.to_datetime(max_d)

# Category Filter: Clean dropdown with All pre-selected cleanly
all_categories = sorted(df["Product_Category"].unique().tolist())
cat_filter_choice = st.sidebar.selectbox(
    "Filter by Specific Category",
    options=["All Categories (Full Catalog)"] + all_categories
)

if cat_filter_choice == "All Categories (Full Catalog)":
    selected_categories = all_categories
else:
    selected_categories = [cat_filter_choice]

# Filter Dataset
filtered_df = df[
    (df["Product_Category"].isin(selected_categories)) &
    (df["Order_Date"] >= start_date) &
    (df["Order_Date"] <= end_date)
]

# Calculate KPIs
kpis = compute_executive_kpis(filtered_df)

# DrivenData Card Grid
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f\"\"\"
    <div class='metric-box'>
        <div class='metric-badge'>SETTLED REVENUE</div>
        <div class='metric-value'>₹{kpis['net_revenue']:,.2f}</div>
        <div class='metric-sub'>Realized in Bank</div>
    </div>
    \"\"\", unsafe_allow_html=True)

with c2:
    st.markdown(f\"\"\"
    <div class='metric-box' style='border-top-color: #E11D48;'>
        <div class='metric-badge' style='color: #E11D48;'>LOST REVENUE (LEAKAGE)</div>
        <div class='metric-value' style='color: #E11D48;'>₹{kpis['revenue_lost']:,.2f}</div>
        <div class='metric-sub'>{kpis['leakage_rate']:.1f}% Lost to Returns / Failures</div>
    </div>
    \"\"\", unsafe_allow_html=True)

with c3:
    st.markdown(f\"\"\"
    <div class='metric-box' style='border-top-color: #0284C7;'>
        <div class='metric-badge'>AVERAGE ORDER VALUE</div>
        <div class='metric-value'>₹{kpis['avg_order_value']:,.2f}</div>
        <div class='metric-sub'>Gross Basket Size</div>
    </div>
    \"\"\", unsafe_allow_html=True)

with c4:
    st.markdown(f\"\"\"
    <div class='metric-box' style='border-top-color: #10B981;'>
        <div class='metric-badge' style='color: #10B981;'>SETTLEMENT RATE</div>
        <div class='metric-value' style='color: #0F2D4A;'>{kpis['settlement_ratio']:.1f}%</div>
        <div class='metric-sub'>{kpis['settled_orders']:,} of {kpis['total_orders']:,} Orders Settled</div>
    </div>
    \"\"\", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main Navigation Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📦 Product Category Boxes",
    "📈 Revenue Overview",
    "🔍 Returns & Failure Root Causes",
    "👥 Customer Retention (RFM)"
])

config = {'displayModeBar': False}

with tab1:
    st.markdown("<h4 style='color: #0F2D4A; font-family: Space Grotesk; margin-bottom: 16px;'>Product Category Performance Matrix</h4>", unsafe_allow_html=True)
    cat_summary = get_category_risk_profile(filtered_df)
    
    # 3-column card grid (DrivenData Card Boxes)
    for i in range(0, len(cat_summary), 3):
        row_cols = st.columns(3)
        for j in range(3):
            if i + j < len(cat_summary):
                row = cat_summary.iloc[i + j]
                with row_cols[j]:
                    st.markdown(f\"\"\"
                    <div class='category-card'>
                        <div class='metric-badge'>CATEGORY</div>
                        <div class='category-name'>{row['Product_Category']}</div>
                        <div class='category-rev'>₹{row['Gross_Revenue']:,.2f}</div>
                        <div style='font-size: 13px; color: #64748B; margin-top: 6px;'>
                            Settlement Rate: <b style='color: #0284C7;'>{row['Settlement_Rate']}%</b> • Orders: <b>{row['Total_Orders']:,}</b>
                        </div>
                    </div>
                    \"\"\", unsafe_allow_html=True)

with tab2:
    col1, col2 = st.columns([1.6, 1.0])
    with col1:
        monthly_df = get_monthly_revenue_breakdown(filtered_df)
        fig_monthly = px.area(
            monthly_df, x="Month_Year", y=["Net_Revenue", "Revenue_Lost"],
            title="Monthly Revenue Realized vs. Lost (2023 – Present)",
            labels={"value": "Amount (INR)", "Month_Year": "Timeline"},
            color_discrete_map={"Net_Revenue": "#0284C7", "Revenue_Lost": "#E11D48"},
            template="plotly_white"
        )
        fig_monthly.update_layout(
            margin=dict(l=20, r=20, t=50, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_monthly, config=config)
        
    with col2:
        status_dist = filtered_df.groupby("Order_Status")["Gross_Amount"].sum().reset_index()
        fig_pie = px.pie(
            status_dist, names="Order_Status", values="Gross_Amount", hole=0.55,
            title="Order Settlement Distribution",
            color_discrete_sequence=["#0284C7", "#E11D48", "#F59E0B", "#10B981"],
            template="plotly_white"
        )
        fig_pie.update_layout(margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig_pie, config=config)

with tab3:
    col3, col4 = st.columns(2)
    with col3:
        cat_risk = get_category_risk_profile(filtered_df)
        fig_bar = px.bar(
            cat_risk, x="Product_Category", y=["Gross_Revenue", "Revenue_Lost"],
            barmode="group",
            title="Gross Revenue vs. Returns by Category",
            labels={"value": "Amount (INR)", "Product_Category": "Category"},
            color_discrete_map={"Gross_Revenue": "#0F2D4A", "Revenue_Lost": "#E11D48"},
            template="plotly_white"
        )
        fig_bar.update_layout(xaxis_tickangle=-40, margin=dict(l=20, r=20, t=50, b=80))
        st.plotly_chart(fig_bar, config=config)
        
    with col4:
        root_causes = get_root_cause_breakdown(filtered_df)
        fig_root = px.bar(
            root_causes, x="Revenue_Lost", y="Failure_or_Return_Reason", orientation="h",
            title="Top Financial Loss Drivers (Returns & Gateway Failures)",
            labels={"Revenue_Lost": "Lost Amount (INR)", "Failure_or_Return_Reason": "Reason"},
            color="Revenue_Lost",
            color_continuous_scale="Reds",
            template="plotly_white"
        )
        fig_root.update_layout(margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig_root, config=config)

with tab4:
    rfm_df = compute_rfm_segments(filtered_df)
    if not rfm_df.empty:
        fig_rfm = px.scatter(
            rfm_df, x="Recency", y="Monetary", size="Frequency", color="Tier",
            hover_data=["Customer_ID", "Tenure"],
            title="Customer Retention Cohorts (Recency vs. Lifetime Spend)",
            labels={"Recency": "Days Since Last Order", "Monetary": "Total Spend (INR)"},
            color_discrete_map={
                "Bronze Tier": "#64748B",
                "Silver Tier": "#0284C7",
                "Gold VIP Tier": "#0F2D4A"
            },
            template="plotly_white"
        )
        fig_rfm.update_layout(margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig_rfm, config=config)
    else:
        st.info("ℹ️ Insufficient settled transactions in the current filter range to construct customer RFM cohorts.")

# Data Export
with st.expander("📥 Inspect & Export Filtered Audit Dataset"):
    st.dataframe(filtered_df)
    csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_bytes,
        file_name="ecommerce_revenue_analytics.csv",
        mime="text/csv"
    )
"""

os.makedirs('src', exist_ok=True)
with open('src/data_loader.py', 'w') as f:
    f.write(data_loader_code)
with open('src/analytics.py', 'w') as f:
    f.write(analytics_code)
with open('app.py', 'w') as f:
    f.write(app_code)

print("SUCCESS: DrivenData theme applied cleanly.")
