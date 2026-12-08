from io import BytesIO
import pandas as pd
import pytest
from finsight.importers import import_statement, number
from finsight.financial import FinancialError
from finsight.templates import template_csv, template_xlsx


@pytest.mark.parametrize("filename", ["financial.csv", "financial.xlsx", "financial_html.xls", "financial_binary.xls"])
def test_supported_real_content_formats(statements, filename):
    d = statements[["company_id", "fiscal_year", "currency", "current_assets", "current_liabilities", "total_assets", "total_liabilities"]]
    if filename.endswith("csv"):
        content = d.to_csv(index=False).encode("utf-8-sig")
    elif filename.endswith("xlsx"):
        buf = BytesIO()
        d.to_excel(buf, index=False)
        content = buf.getvalue()
    elif filename == "financial_binary.xls":
        import xlwt
        book = xlwt.Workbook()
        sheet = book.add_sheet("TEST_FIXTURE_ONLY")
        for col, label in enumerate(d.columns):
            sheet.write(0, col, label)
        for row, values in enumerate(d.itertuples(index=False, name=None), start=1):
            for col, value in enumerate(values):
                sheet.write(row, col, value)
        buf = BytesIO()
        book.save(buf)
        content = buf.getvalue()
        assert content.startswith(bytes.fromhex("d0cf11e0"))
    else:
        content = d.to_html(index=False).encode("utf-8")
    parsed = import_statement(content, filename)
    assert parsed.fiscal_year.tolist() == d.fiscal_year.tolist()
    assert parsed.current_assets.tolist() == d.current_assets.tolist()
    assert parsed.equity.notna().all()


def test_vietnamese_numbers_explicit_locale():
    assert number("(1.234,56)", "vi") == pytest.approx(-1234.56)
    assert number("1,234.56", "en") == pytest.approx(1234.56)
    assert number("—", "vi") != number("—", "vi")


def test_vietnamese_field_mapping_and_horizontal_years():
    content = "Chỉ tiêu;2024;2025\nTổng tài sản;1.234,56;2.345,67\nNợ phải trả;500,00;800,00\n".encode("utf-8")
    d = import_statement(content, "table.csv", locale="vi", company_id="TEST_ONLY", currency="VND")
    assert d.total_assets.tolist() == pytest.approx([1234.56, 2345.67])
    assert d.equity.iloc[0] == pytest.approx(734.56)


def test_missing_company_metadata_actionable():
    with pytest.raises(FinancialError, match="company_id"):
        import_statement(b"fiscal_year,total_assets\n2025,100", "test.csv")


def test_unsupported_layout_and_extension_actionable():
    with pytest.raises(FinancialError, match="mẫu"):
        import_statement(b"one,two\n1,2", "test.csv")
    with pytest.raises(FinancialError, match="CSV"):
        import_statement(b"text", "test.txt")


def test_templates_have_no_fabricated_financial_rows():
    assert pd.read_csv(BytesIO(template_csv())).empty
    assert pd.read_excel(BytesIO(template_xlsx()), sheet_name="Financial statements").empty
    assert len(pd.read_excel(BytesIO(template_xlsx()), sheet_name="Instructions")) > 10


def test_import_does_not_present_estimated_records_as_actual():
    content = b"company_id,fiscal_year,total_assets,data_origin\nTEST_ONLY,2025,100,estimated\n"
    with pytest.raises(FinancialError, match="thực"):
        import_statement(content, "estimated.csv")
