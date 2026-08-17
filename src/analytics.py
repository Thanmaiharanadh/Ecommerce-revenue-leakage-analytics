import pandas as pd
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
