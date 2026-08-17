import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
from src.data_loader import validate_and_load_data, REQUIRED_COLUMNS, DEPARTMENT_IMAGES
from src.analytics import (
    compute_executive_kpis,
    get_monthly_revenue_breakdown,
    get_category_risk_profile,
    get_root_cause_breakdown,
    compute_rfm_segments
)

st.set_page_config(
    page_title="E-Commerce Revenue Analytics",
    page_icon="📊",
    layout="wide"
)

# Custom High-End Styling with Smooth 3D Motion Physics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        scroll-behavior: smooth;
    }

    /* Redesigned Elevated Light Sidebar */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
        box-shadow: 2px 0 12px rgba(15, 23, 42, 0.03) !important;
    }
    [data-testid="stSidebar"] * {
        color: #0F172A !important;
    }
    
    .sidebar-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 20px;
    }

    /* Keyframe Scroll Animations */
    @keyframes smoothSlideUp {
        0% {
            opacity: 0;
            transform: translateY(24px);
        }
        100% {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* Centered Title with Monochromatic Luxury Slate Tone */
    .hero-container {
        text-align: center;
        padding: 15px 0 30px 0;
        animation: smoothSlideUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    
    .hero-title {
        font-family: 'Outfit', sans-serif;
        font-size: 42px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -1.2px;
        margin-bottom: 10px;
    }
    
    .hero-desc {
        font-size: 16px;
        color: #475569;
        max-width: 820px;
        margin: 0 auto 16px auto;
        line-height: 1.6;
    }

    .hero-pill {
        display: inline-block;
        border: 1px solid #CBD5E1;
        background: #FFFFFF;
        color: #0F172A;
        padding: 6px 18px;
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.8px;
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.04);
    }

    /* 3D Motion Summary Cards */
    .kpi-card-3d {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 22px 24px;
        box-shadow: 0 4px 6px -1px rgba(15, 23, 42, 0.04), 0 2px 4px -2px rgba(15, 23, 42, 0.02);
        margin-bottom: 24px;
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        perspective: 1000px;
    }
    
    .kpi-card-3d:hover {
        transform: translateY(-8px) scale(1.015);
        box-shadow: 0 20px 25px -5px rgba(15, 23, 42, 0.08), 0 10px 10px -5px rgba(15, 23, 42, 0.04);
        border-color: #0F172A;
    }
    
    .kpi-tag {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        color: #64748B;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    
    .kpi-val {
        font-family: 'Outfit', sans-serif;
        font-size: 28px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 4px;
        white-space: nowrap;
    }
    
    .kpi-sub {
        font-size: 13px;
        color: #64748B;
        font-weight: 500;
    }

    /* 3D Visual Product Cards with Cover Photos */
    .product-3d-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 20px;
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.04);
        transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        height: 100%;
    }
    
    .product-3d-box:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 20px 30px rgba(15, 23, 42, 0.1);
        border-color: #0F172A;
    }
    
    .product-img-wrap {
        width: 100%;
        height: 140px;
        overflow: hidden;
        position: relative;
    }
    
    .product-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 0.6s ease;
    }
    
    .product-3d-box:hover .product-img {
        transform: scale(1.08);
    }
    
    .product-info-wrap {
        padding: 16px 18px;
    }
    
    .product-dept-title {
        font-family: 'Outfit', sans-serif;
        font-size: 16px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 6px;
    }
    
    .product-dept-rev {
        font-family: 'Outfit', sans-serif;
        font-size: 20px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 6px;
    }
</style>
""", unsafe_allow_html=True)

# Centered Header
current_yr = datetime.today().year
st.markdown(f"""
<div class='hero-container'>
    <div class='hero-title'>E-Commerce Revenue Analytics</div>
    <div class='hero-desc'>An enterprise transactional health & revenue recovery intelligence engine. Audits daily settlement streams, quantifies return and gateway leakage, and evaluates customer lifetime value (LTV) cohorts across multi-channel retail operations.</div>
    <div class='hero-pill'>2023 – {current_yr} ACTIVE AUDIT ENGINE</div>
</div>
""", unsafe_allow_html=True)

# Sidebar Card 1: Ingestion
st.sidebar.markdown("""
<div class='sidebar-card'>
    <div style='font-size: 13px; font-weight: 700; color: #0F172A; text-transform: uppercase; margin-bottom: 8px;'>📁 Data Pipeline</div>
    <div style='font-size: 12px; color: #64748B; margin-bottom: 12px;'>Upload live transactional data or export schema specifications.</div>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.sidebar.file_uploader("Upload Company CSV", type=["csv"])

sample_template = pd.DataFrame(columns=REQUIRED_COLUMNS)
st.sidebar.download_button(
    label="📄 Download Schema Template",
    data=sample_template.to_csv(index=False).encode("utf-8"),
    file_name="ecommerce_analytics_template.csv",
    mime="text/csv"
)

st.sidebar.markdown("<br>", unsafe_allow_html=True)

# Load Data
df, err_msg = validate_and_load_data(uploaded_file)
if err_msg:
    st.error(f"⚠️ **Data Notice:** {err_msg}")
    st.stop()

# Sidebar Card 2: Filter Controls
st.sidebar.markdown("""
<div class='sidebar-card'>
    <div style='font-size: 13px; font-weight: 700; color: #0F172A; text-transform: uppercase; margin-bottom: 8px;'>🔍 Precision Slicing</div>
    <div style='font-size: 12px; color: #64748B;'>Select timeframe, product departments, and payment rails.</div>
</div>
""", unsafe_allow_html=True)

available_years = sorted(df["Order_Date"].dt.year.unique().tolist(), reverse=True)
year_options = [f"Year {y}" for y in available_years]

time_preset = st.sidebar.selectbox(
    "Timeline",
    options=["All Data (2023 – Present)"] + year_options + ["Jan – Mar", "Apr – Jun", "Jul – Sep", "Oct – Dec", "Custom Range"]
)

if time_preset == "All Data (2023 – Present)":
    start_date, end_date = pd.to_datetime("2023-01-01"), pd.to_datetime(datetime.today())
elif time_preset.startswith("Year "):
    selected_yr = int(time_preset.replace("Year ", ""))
    start_date, end_date = pd.to_datetime(f"{selected_yr}-01-01"), pd.to_datetime(f"{selected_yr}-12-31")
elif time_preset == "Jan – Mar":
    start_date, end_date = pd.to_datetime(f"{current_yr}-01-01"), pd.to_datetime(f"{current_yr}-03-31")
elif time_preset == "Apr – Jun":
    start_date, end_date = pd.to_datetime(f"{current_yr}-04-01"), pd.to_datetime(f"{current_yr}-06-30")
elif time_preset == "Jul – Sep":
    start_date, end_date = pd.to_datetime(f"{current_yr}-07-01"), pd.to_datetime(f"{current_yr}-09-30")
elif time_preset == "Oct – Dec":
    start_date, end_date = pd.to_datetime(f"{current_yr}-10-01"), pd.to_datetime(f"{current_yr}-12-31")
else:
    min_d = df["Order_Date"].min().to_pydatetime()
    max_d = df["Order_Date"].max().to_pydatetime()
    c_dates = st.sidebar.date_input("Custom Range", value=[min_d, max_d], min_value=min_d, max_value=max_d)
    if len(c_dates) == 2:
        start_date, end_date = pd.to_datetime(c_dates[0]), pd.to_datetime(c_dates[1])
    else:
        start_date, end_date = pd.to_datetime(min_d), pd.to_datetime(max_d)

all_categories = sorted(df["Product_Category"].unique().tolist())
cat_choice = st.sidebar.selectbox(
    "Product Department",
    options=["All Departments"] + all_categories
)

all_payments = sorted(df["Payment_Method"].unique().tolist())
pay_choice = st.sidebar.selectbox(
    "Payment Method",
    options=["All Payment Rails"] + all_payments
)

selected_categories = all_categories if cat_choice == "All Departments" else [cat_choice]
selected_payments = all_payments if pay_choice == "All Payment Rails" else [pay_choice]

filtered_df = df[
    (df["Product_Category"].isin(selected_categories)) &
    (df["Payment_Method"].isin(selected_payments)) &
    (df["Order_Date"] >= start_date) &
    (df["Order_Date"] <= end_date)
]

# Calculate Summary KPIs
kpis = compute_executive_kpis(filtered_df)

# 3D Motion Summary Cards
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class='kpi-card-3d'>
        <div class='kpi-tag'>SETTLED REVENUE</div>
        <div class='kpi-val'>₹{kpis['net_revenue']:,.2f}</div>
        <div class='kpi-sub'>Delivered & Settled In Bank</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class='kpi-card-3d' style='border-top: 3px solid #E11D48;'>
        <div class='kpi-tag' style='color: #E11D48;'>REVENUE LEAKAGE (LOSS)</div>
        <div class='kpi-val' style='color: #E11D48;'>₹{kpis['revenue_lost']:,.2f}</div>
        <div class='kpi-sub'>{kpis['leakage_rate']:.1f}% Lost to Returns / Failures</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class='kpi-card-3d'>
        <div class='kpi-tag'>AVERAGE ORDER VALUE</div>
        <div class='kpi-val'>₹{kpis['avg_order_value']:,.2f}</div>
        <div class='kpi-sub'>Gross Basket Ticket Size</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class='kpi-card-3d' style='border-top: 3px solid #10B981;'>
        <div class='kpi-tag' style='color: #10B981;'>SETTLEMENT RATIO</div>
        <div class='kpi-val'>{kpis['settlement_ratio']:.1f}%</div>
        <div class='kpi-sub'>{kpis['settled_orders']:,} of {kpis['total_orders']:,} Orders Settled</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Main Visual Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🖼️ Product Department Gallery",
    "📈 Revenue Trends & Trajectory",
    "🔍 Risk & Return Root Causes",
    "👥 Customer Retention (RFM)"
])

chart_config = {"displayModeBar": False}

with tab1:
    st.markdown("<h4 style='font-family: Outfit; color: #0F172A; margin-bottom: 20px;'>Department Portfolios & Financial Performance</h4>", unsafe_allow_html=True)
    cat_summary = get_category_risk_profile(filtered_df)
    
    # 3-Column Card Grid with High-Resolution Photography
    for i in range(0, len(cat_summary), 3):
        row_cols = st.columns(3)
        for j in range(3):
            if i + j < len(cat_summary):
                row = cat_summary.iloc[i + j]
                img_url = DEPARTMENT_IMAGES.get(row['Product_Category'], "https://images.unsplash.com/photo-1472851294608-062f824d29cc?w=600&auto=format&fit=crop&q=80")
                with row_cols[j]:
                    st.markdown(f"""
                    <div class='product-3d-box'>
                        <div class='product-img-wrap'>
                            <img src='{img_url}' class='product-img' alt='{row['Product_Category']}' />
                        </div>
                        <div class='product-info-wrap'>
                            <div class='product-dept-title'>{row['Product_Category']}</div>
                            <div class='product-dept-rev'>₹{row['Gross_Revenue']:,.2f}</div>
                            <div style='font-size: 13px; color: #64748B; margin-top: 4px;'>
                                Settlement Rate: <b style='color: #0F172A;'>{row['Settlement_Rate']}%</b> • Orders: <b>{row['Total_Orders']:,}</b>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

with tab2:
    col1, col2 = st.columns([1.6, 1.0])
    with col1:
        monthly_df = get_monthly_revenue_breakdown(filtered_df)
        fig_monthly = px.area(
            monthly_df, x="Month_Year", y=["Net_Revenue", "Revenue_Lost"],
            title="Monthly Revenue Realized vs. Lost (2023 – Present)",
            labels={"value": "Amount (INR)", "Month_Year": "Timeline"},
            color_discrete_map={"Net_Revenue": "#0F172A", "Revenue_Lost": "#E11D48"},
            template="plotly_white"
        )
        fig_monthly.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Plus Jakarta Sans"),
            margin=dict(l=20, r=20, t=50, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        fig_monthly.update_xaxes(showgrid=True, gridcolor="#F1F5F9")
        fig_monthly.update_yaxes(showgrid=True, gridcolor="#F1F5F9")
        st.plotly_chart(fig_monthly, config=chart_config)
        
    with col2:
        status_dist = filtered_df.groupby("Order_Status")["Gross_Amount"].sum().reset_index()
        fig_pie = px.pie(
            status_dist, names="Order_Status", values="Gross_Amount", hole=0.55,
            title="Order Settlement Distribution",
            color_discrete_sequence=["#0F172A", "#E11D48", "#F59E0B", "#10B981"],
            template="plotly_white"
        )
        fig_pie.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Plus Jakarta Sans"),
            margin=dict(l=20, r=20, t=50, b=20)
        )
        st.plotly_chart(fig_pie, config=chart_config)

with tab3:
    col3, col4 = st.columns(2)
    with col3:
        cat_risk = get_category_risk_profile(filtered_df)
        fig_bar = px.bar(
            cat_risk, x="Product_Category", y=["Gross_Revenue", "Revenue_Lost"],
            barmode="group",
            title="Gross Revenue vs. Returns by Department",
            labels={"value": "Amount (INR)", "Product_Category": "Department"},
            color_discrete_map={"Gross_Revenue": "#0F172A", "Revenue_Lost": "#E11D48"},
            template="plotly_white"
        )
        fig_bar.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Plus Jakarta Sans"),
            xaxis_tickangle=-40, margin=dict(l=20, r=20, t=50, b=80)
        )
        fig_bar.update_xaxes(showgrid=False)
        fig_bar.update_yaxes(showgrid=True, gridcolor="#F1F5F9")
        st.plotly_chart(fig_bar, config=chart_config)
        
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
        fig_root.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Plus Jakarta Sans"),
            margin=dict(l=20, r=20, t=50, b=20)
        )
        fig_root.update_xaxes(showgrid=True, gridcolor="#F1F5F9")
        fig_root.update_yaxes(showgrid=False)
        st.plotly_chart(fig_root, config=chart_config)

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
                "Gold VIP Tier": "#0F172A"
            },
            template="plotly_white"
        )
        fig_rfm.update_layout(
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", family="Plus Jakarta Sans"),
            margin=dict(l=20, r=20, t=50, b=20)
        )
        fig_rfm.update_xaxes(showgrid=True, gridcolor="#F1F5F9")
        fig_rfm.update_yaxes(showgrid=True, gridcolor="#F1F5F9")
        st.plotly_chart(fig_rfm, config=chart_config)
    else:
        st.info("ℹ️ Insufficient settled transactions in the current filter range to construct customer RFM cohorts.")

# Data Export
with st.expander("📥 Inspect & Export Filtered Audit Dataset"):
    st.dataframe(filtered_df)
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data (CSV)",
        data=csv_bytes,
        file_name="ecommerce_revenue_analytics.csv",
        mime="text/csv"
    )
