from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = "1.0.0"
FEATURE_VERSION = "1.0.0-average-balances"
FIELDS = ["current_assets", "current_liabilities", "inventory", "total_assets",
          "total_liabilities", "equity", "revenue", "cost_of_goods_sold", "net_income",
          "gross_profit", "retained_earnings"]
RATIOS = ["current_ratio", "quick_ratio", "inventory_turnover", "roe", "roa", "debt_to_equity"]
KEY = ["company_id", "fiscal_year", "period_type", "fiscal_period"]
TEMPLATE_COLUMNS = ["company_id", "company_name", "ticker", "fiscal_year", "period_type",
                    "fiscal_period", "currency", "unit_scale"] + FIELDS[:9]
METRICS = {
    "current_ratio": ("Current Ratio", "Thanh toán hiện hành", "Tài sản ngắn hạn / Nợ ngắn hạn", "lần", "Khả năng đáp ứng nợ ngắn hạn; phụ thuộc chất lượng tài sản và ngành."),
    "quick_ratio": ("Quick Ratio", "Thanh toán nhanh", "(Tài sản ngắn hạn − Hàng tồn kho) / Nợ ngắn hạn", "lần", "Công thức giản lược, chưa loại chi phí trả trước; không phải tiền sẵn có."),
    "inventory_turnover": ("Inventory Turnover", "Vòng quay tồn kho", "Giá vốn / Tồn kho bình quân đầu và cuối năm", "vòng/năm", "Cần số dư năm liền trước; phụ thuộc ngành và cách ghi nhận giá vốn."),
    "roe": ("ROE", "Sinh lời trên vốn chủ", "Lợi nhuận sau thuế / Vốn chủ sở hữu bình quân", "%", "Vốn âm hoặc đổi dấu làm tỷ lệ khó diễn giải; không suy ra sức khỏe từ dấu tỷ lệ."),
    "roa": ("ROA", "Sinh lời trên tài sản", "Lợi nhuận sau thuế / Tổng tài sản bình quân", "%", "Cần số dư năm liền trước; chịu ảnh hưởng chính sách kế toán."),
    "debt_to_equity": ("Debt-to-Equity", "Nợ trên vốn chủ", "Tổng nợ phải trả / Vốn chủ sở hữu cuối kỳ", "lần", "Dùng tổng nợ phải trả. Vốn âm không có nghĩa đòn bẩy thấp."),
}


def feature_names(years):
    if years not in (1, 3, 5):
        raise ValueError("Chỉ hỗ trợ chiến lược 1, 3 hoặc 5 năm.")
    return [f"{ratio}_t_minus_{lag}" for lag in range(years - 1, -1, -1) for ratio in RATIOS]


def tooltip(ratio):
    en, vi, formula, unit, caveat = METRICS[ratio]
    return f"{en} — {vi}\n\nCông thức: {formula}. Đơn vị: {unit}.\n\n{caveat} Không áp dụng một ngưỡng tốt/xấu chung cho mọi ngành."
