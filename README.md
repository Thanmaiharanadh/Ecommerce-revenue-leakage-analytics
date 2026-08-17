# E-Commerce Revenue Leakage & Customer Retention Engine

An enterprise-grade analytical dashboard engineered to track transactional health, quantify revenue leakage from payment failures and returns, and perform RFM customer segmentation in real time.

## Tech Stack & Architecture
- Language: Python 3.10+
- Data Engineering & Analysis: Pandas, NumPy
- Interactive Visualization: Streamlit, Plotly Express
- Architecture Pattern: Modular ETL Pipeline (src/data_loader.py -> src/analytics.py -> app.py)

## Key Analytical Features
1. Automated ETL & Preprocessing: Cleans transactional records, calculates net discount-adjusted revenues, and tags failed/refunded states.
2. Executive KPI Dashboard: Real-time metrics for Net Completed Revenue, Lost Revenue Leakage Rate, and Average Order Value (AOV).
3. Time-Series Settlement Diagnostics: Comparative daily tracking of settled vs. leaked revenue.
4. Category Vulnerability Matrix: Quantifies gross revenue vs. leakage rates across product categories.
5. RFM Segmentation Engine: Quantile-based tiering (Bronze, Silver, Gold) mapping Recency against Monetary customer value.

## Author
- Shaik Abdulmajid
- Thanmai Haranadh
