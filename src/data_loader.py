import pandas as pd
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

DEPARTMENT_IMAGES = {
    "Consumer Electronics & Mobiles": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&auto=format&fit=crop&q=80",
    "Computing & Laptops": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600&auto=format&fit=crop&q=80",
    "Audio & Smart Wearables": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80",
    "Men's Fashion & Apparel": "https://images.unsplash.com/photo-1617137984095-74e4e5e3613f?w=600&auto=format&fit=crop&q=80",
    "Women's Ethnic & Western": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&auto=format&fit=crop&q=80",
    "Footwear & Sneakers": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop&q=80",
    "Watches & Fine Jewelry": "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=600&auto=format&fit=crop&q=80",
    "Home Decor & Furniture": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=600&auto=format&fit=crop&q=80",
    "Kitchen & Appliances": "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?w=600&auto=format&fit=crop&q=80",
    "Beauty & Personal Care": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=600&auto=format&fit=crop&q=80",
    "Sports & Fitness": "https://images.unsplash.com/photo-1517838277536-f5f99be501cd?w=600&auto=format&fit=crop&q=80",
    "Automotive Accessories": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=600&auto=format&fit=crop&q=80"
}

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Customer_ID", "Product_Category", 
    "Gross_Amount", "Discount_Percent", "Payment_Method", 
    "Order_Status", "Failure_or_Return_Reason", "Customer_Tenure_Months"
]

def generate_enterprise_data(n_records: int = 9000) -> pd.DataFrame:
    np.random.seed(42)
    today_date = datetime.today().strftime("%Y-%m-%d")
    date_range = pd.date_range(start="2023-01-01", end=today_date)
    
    cats = list(CATALOG_SPEC.keys())
    cat_weights = [0.14, 0.12, 0.10, 0.09, 0.10, 0.08, 0.07, 0.07, 0.07, 0.06, 0.05, 0.05]
    chosen_cats = np.random.choice(cats, n_records, p=cat_weights)
    
    order_values = [np.round(np.random.uniform(CATALOG_SPEC[c][0], CATALOG_SPEC[c][1]), 2) for c in chosen_cats]
    payment_methods = ["UPI / Instant Pay", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery (COD)"]
    pay_weights = [0.50, 0.25, 0.12, 0.05, 0.08]
    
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
        "Customer_ID": [f"CUST_{np.random.randint(1000, 4200):04d}" for _ in range(n_records)],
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
