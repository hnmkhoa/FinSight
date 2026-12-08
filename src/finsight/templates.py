from io import BytesIO
import pandas as pd
from .contracts import TEMPLATE_COLUMNS, FIELDS


def template_csv():
    return (",".join(TEMPLATE_COLUMNS) + "\n").encode("utf-8-sig")


def template_xlsx():
    buffer = BytesIO()
    descriptions = {
        "company_id": "Mã doanh nghiệp bắt buộc; giữ nhất quán giữa các tệp.",
        "company_name": "Tên công ty theo báo cáo; không tự suy đoán.", "ticker": "Mã chứng khoán nếu biết.",
        "fiscal_year": "Năm tài chính nguyên. Một dòng cho mỗi kỳ.",
        "period_type": "annual / quarterly / ytd / ttm. Để trống chỉ khi là báo cáo năm.",
        "fiscal_period": "FY cho năm; Q1, Q2, Q3, Q4 cho quý. Quý cần khai báo rõ.",
        "currency": "VND, USD... Bắt buộc xác nhận để ghép số dư tính tỷ lệ bình quân.",
        "unit_scale": "1 = đơn vị tiền; 1000 = nghìn; 1000000 = triệu; 1000000000 = tỷ.",
        "current_assets": "Tài sản ngắn hạn", "current_liabilities": "Tổng nợ ngắn hạn",
        "inventory": "Tồn kho thuần theo giá trị ghi sổ", "total_assets": "Tổng tài sản cuối kỳ",
        "total_liabilities": "Tổng nợ phải trả, gồm ngắn và dài hạn", "equity": "Tổng vốn chủ sở hữu cuối kỳ",
        "revenue": "Doanh thu thuần", "cost_of_goods_sold": "Giá vốn là số dương; không tự đổi dấu trong mẫu.",
        "net_income": "Lợi nhuận sau thuế toàn doanh nghiệp, không chỉ phần cổ đông mẹ.",
    }
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame(columns=TEMPLATE_COLUMNS).to_excel(writer, sheet_name="Financial statements", index=False)
        pd.DataFrame([{"field": field, "description": descriptions[field]} for field in TEMPLATE_COLUMNS]).to_excel(writer, sheet_name="Instructions", index=False)
        for sheet in writer.book.worksheets:
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = min(95, max(22, max(len(str(c.value or "")) for c in column) + 2))
            for cell in sheet[1]:
                from openpyxl.styles import Font, PatternFill
                cell.font = Font(color="FFFFFF", bold=True)
                cell.fill = PatternFill("solid", fgColor="0F766E")
    return buffer.getvalue()
