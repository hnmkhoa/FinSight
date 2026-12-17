from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from finsight.contracts import ROOT


def click_button(app, label):
    next(b for b in app.button if b.label == label).click().run(timeout=30)
    assert not app.exception


def test_prediction_is_entry_point_and_reports_are_secondary():
    app = AppTest.from_file(str(ROOT / "app/main.py")).run(timeout=30)
    assert not app.exception
    assert app.title[0].value == "Dự báo phá sản năm kế tiếp"
    assert app.sidebar.radio[0].options == ["Dự báo phá sản", "Cơ sở tài chính", "Nghiên cứu mô hình"]
    for page in ("Cơ sở tài chính", "Nghiên cứu mô hình"):
        app.sidebar.radio[0].set_value(page).run(timeout=30)
        assert not app.exception, page


def test_complete_annual_data_predicts_and_retains_comparison(statements):
    if not (ROOT / "models/registry.json").exists():
        pytest.skip("Trained models required")
    app = AppTest.from_file(str(ROOT / "app/main.py"))
    app.session_state["records"] = statements
    app.run(timeout=30)
    assert not app.exception
    assert app.session_state["prediction"]["prediction_year"] == 2026
    assert app.session_state["prediction"]["company_id"] == "TEST_FIXTURE_ONLY"
    assert app.sidebar.radio[0].value == "Dự báo phá sản"
    click_button(app, "So sánh mô hình")
    assert len(app.session_state["comparisons"][0]) == 4
    app.run(timeout=30)
    assert app.session_state["comparisons"][0]
    app.sidebar.radio[0].set_value("Cơ sở tài chính").run(timeout=30)
    assert not app.exception and len(app.metric) >= 10
    click_button(app, "Quay lại dự báo phá sản")
    assert app.session_state["prediction"]["prediction_year"] == 2026
    app.sidebar.radio[0].set_value("Nghiên cứu mô hình").run(timeout=30)
    assert not app.exception


@pytest.mark.parametrize("filename", ["POM_BCTC_Tom_Tat.xls", "VNM_BCTC_Tom_Tat.xls"])
def test_owner_imports_render_and_reject_incompatible_predictions(filename):
    path = ROOT / filename
    if not path.exists():
        pytest.skip("Owner originals not redistributed")
    from finsight.importers import import_statement
    records = import_statement(path.read_bytes(), filename, cafef_only=True)
    app = AppTest.from_file(str(ROOT / "app/main.py"))
    app.session_state["records"] = records
    app.run(timeout=30)
    assert not app.exception
    assert "prediction" not in app.session_state
    assert any("Chưa thể dự báo phá sản" in sub.value for sub in app.subheader)
    assert not any("báo cáo năm công khai" in b.label for b in app.button)


@pytest.mark.parametrize("currency, unit_scale", [(None, None), ("VND", 1_000_000)])
def test_owner_pnj_explains_missing_fields_without_changing_source(currency, unit_scale):
    from finsight.importers import import_statement

    path = ROOT / "PNJ_BCTC_Tom_Tat.xls"
    if not path.exists():
        pytest.skip("Owner PNJ original not redistributed")
    original = path.read_bytes()
    records = import_statement(original, path.name, cafef_only=True, company_id="PNJ", currency=currency, unit_scale=unit_scale)
    assert records.fiscal_year.tolist() == [2013, 2014, 2016, 2017, 2022, 2023, 2024, 2025]
    app = AppTest.from_file(str(ROOT / "app/main.py"))
    app.session_state["records"] = records
    app.run(timeout=30)
    assert not app.exception
    assert "prediction" not in app.session_state
    diagnosis = "\n".join(str(item.value) for item in app.markdown)
    assert "Thiếu Giá vốn hàng bán trong báo cáo kết quả kinh doanh năm 2025" in diagnosis
    assert "Thiếu Lợi nhuận sau thuế toàn doanh nghiệp trong báo cáo kết quả kinh doanh năm 2025" in diagnosis
    assert ("Cần xác nhận tiền tệ và đơn vị số tiền cho báo cáo năm 2024, 2025" in diagnosis) == (currency is None)
    assert not any("báo cáo năm công khai" in b.label for b in app.button)
    assert path.read_bytes() == original


def test_cafef_folder_merges_numbered_exports_and_refreshes(tmp_path, monkeypatch, statements):
    if not (ROOT / "models/registry.json").exists():
        pytest.skip("Trained models required")
    app = AppTest.from_file(str(ROOT / "app/main.py")).run(timeout=30)
    import prediction_view
    monkeypatch.setattr(prediction_view, "CAFEF_DIR", tmp_path)

    def write_report(suffix, start, end):
        years = statements.set_index("fiscal_year").loc[start:end]
        income = years[["revenue", "cost_of_goods_sold", "net_income"]].T.rename_axis(columns=None)
        balance = years[["current_assets", "current_liabilities", "inventory", "total_assets", "total_liabilities", "equity"]].T.rename_axis(columns=None)
        income.index.name = "Kết quả kinh doanh"
        balance.index.name = "Cân đối kế toán"
        path = tmp_path / f"TESTSTK_BCTC_Tom_Tat ({suffix}).xls"
        path.write_text('<html><head><meta charset="utf-8"></head><body>'
                        + income.reset_index().to_html(index=False) + balance.reset_index().to_html(index=False)
                        + '</body></html>', encoding="utf-8")
        return path

    latest = write_report(1, 2022, 2025)
    app.radio(key="cafef_input_mode").set_value("folder").run(timeout=30)
    assert not app.exception
    assert app.session_state["records"].fiscal_year.tolist() == [2022, 2023, 2024, 2025]
    earlier = write_report(2, 2020, 2023)
    click_button(app, "Cập nhật danh sách tệp")
    records = app.session_state["records"]
    assert records.company_id.unique().tolist() == ["TESTSTK"]
    assert records.fiscal_year.tolist() == list(range(2020, 2026))
    assert set(records.loc[records.fiscal_year.eq(2022), "source_reference"].iloc[0].split(" | ")) == {latest.name, earlier.name}

    next(s for s in app.selectbox if s.label == "Tiền tệ nếu tệp thiếu").set_value("VND")
    next(s for s in app.selectbox if s.label == "Đơn vị nếu tệp thiếu").set_value(1).run(timeout=30)
    assert not app.exception
    assert app.session_state["prediction"]["input_years"] == [2021, 2025]
    assert app.session_state["prediction"]["prediction_year"] == 2026

    app.radio(key="cafef_input_mode").set_value("upload").run(timeout=30)
    assert not app.exception and app.session_state["records"] is None
    assert "prediction" not in app.session_state
