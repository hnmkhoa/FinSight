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


def test_public_annual_example_predicts_immediately_and_retains_comparison():
    if not (ROOT / "data/processed/vietnam_normalized.parquet").exists() or not (ROOT / "models/registry.json").exists():
        pytest.skip("Public annual data and trained models required")
    app = AppTest.from_file(str(ROOT / "app/main.py")).run(timeout=30)
    click_button(app, "Xem ví dụ VNM với báo cáo năm công khai")
    assert len(app.session_state["records"]) == 6
    assert app.session_state["prediction"]["prediction_year"] == 2026
    assert app.session_state["prediction"]["company_id"] == "HSX:VNM"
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
    records = import_statement(path.read_bytes(), filename, currency="VND", unit_scale=1)
    app = AppTest.from_file(str(ROOT / "app/main.py"))
    app.session_state["records"] = records
    app.run(timeout=30)
    assert not app.exception
    assert "prediction" not in app.session_state
    assert any("Chưa thể dự báo phá sản" in sub.value for sub in app.subheader)
    if filename.startswith("VNM"):
        click_button(app, "Bổ sung báo cáo năm VNM và dự báo")
        assert app.session_state["records"].company_id.unique().tolist() == ["VNM"]
        assert len(app.session_state["records"]) == 10
        assert app.session_state["prediction"]["company_id"] == "VNM"
        assert app.session_state["prediction"]["input_years"] == [2021,2025]
        revision = app.session_state["input_revision"]
        old_model = app.session_state["prediction"]["model_id"]
        next(s for s in app.radio if s.label == "Mô hình phân loại").set_value("s5_svm").run(timeout=30)
        assert not app.exception
        assert app.session_state["prediction"]["model_id"] != old_model
        assert app.session_state["input_revision"] == revision  # no re-upload
