"""Synthetic arithmetic fixtures ONLY; never used as training data or public examples."""
import pandas as pd
import pytest
from finsight.financial import normalize


@pytest.fixture
def statements():
    return normalize(pd.DataFrame([{
        "company_id": "TEST_FIXTURE_ONLY", "fiscal_year": year, "currency": "VND",
        "current_assets": 100 + n * 10, "current_liabilities": 50,
        "inventory": 20 + n * 2, "total_assets": 200 + n * 20,
        "total_liabilities": 120 + n * 10, "equity": 80 + n * 10,
        "cost_of_goods_sold": 60 + n * 6, "revenue": 120 + n * 12, "net_income": 10 + n,
    } for n, year in enumerate(range(2019, 2026))]))
