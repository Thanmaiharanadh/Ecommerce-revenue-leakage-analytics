import pytest
import pandas as pd
from src.data_loader import generate_synthetic_transactions
from src.analytics import compute_kpis

def test_synthetic_data_generation():
    df = generate_synthetic_transactions(num_records=50)
    assert not df.empty
    assert "Gross_Amount" in df.columns
    assert "Order_Status" in df.columns

def test_kpi_computation():
    df = generate_synthetic_transactions(num_records=50)
    kpis = compute_kpis(df)
    assert isinstance(kpis, dict)
    assert "settled_net_revenue" in kpis
    assert kpis["total_orders"] == 50
