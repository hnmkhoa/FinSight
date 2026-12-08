"""Prediction-first Vietnamese interface; financial statements are supporting evidence."""
from contextlib import contextmanager
import hashlib
import json
import random
import pandas as pd
import streamlit as st
from finsight.contracts import ROOT, FIELDS, RATIOS, METRICS, tooltip
from finsight.financial import FinancialError, normalize, merge_records, calculate_ratios, validate
from finsight.importers import import_statement
from finsight.templates import template_csv, template_xlsx
from finsight.prediction import registry, predict_company, compare_models, RegistryError
from finsight.workflow import prediction_plan, public_annual_history, supplement_annual_records, prediction_context
from supporting_views import overview_page, ratios_page, research_page, formatted

PAGES = ["Dự báo phá sản", "Cơ sở tài chính", "Nghiên cứu mô hình"]
MODEL_NAMES = {"logistic_regression": "Logistic Regression", "svm": "SVM", "random_forest": "Random Forest", "mlp": "Neural Network (MLP)"}
SLOGANS = json.loads((ROOT / "configs/slogans.json").read_text(encoding="utf-8"))


@contextmanager
def processing(status):
    previous = st.session_state.get("last_slogan")
    slogan = random.choice([s for s in SLOGANS if s != previous])
    st.session_state["last_slogan"] = slogan
    with st.spinner(f"{status} · {slogan}"):
        yield


def go_to(page):
    st.session_state["page"] = page


def save_import(frame):
    st.session_state["records"] = frame
    for key in ("prediction", "prediction_context", "comparisons", "comparison_context", "active_company"):
        st.session_state.pop(key, None)
    st.session_state["input_revision"] = st.session_state.get("input_revision", 0) + 1


@st.cache_data(show_spinner=False)
def cached_public(ticker, modified):
    return public_annual_history(ticker)


def find_public(ticker):
    path = ROOT / "data/processed/vietnam_normalized.parquet"
    return cached_public(str(ticker), path.stat().st_mtime_ns) if path.exists() else pd.DataFrame()


def load_example():
    frame = find_public("VNM").copy()
    if not frame.empty:
        save_import(frame)
        go_to(PAGES[0])


def add_public(company_id, ticker):
    public = find_public(ticker).copy()
    combined = supplement_annual_records(st.session_state["records"], public, company_id)
    save_import(combined)
    go_to(PAGES[0])


def active_company():
    data = st.session_state.get("records")
    if data is None or data.empty:
        return None
    ids = sorted(data.company_id.unique())
    if len(ids) > 1:
        company_id = st.selectbox("Doanh nghiệp cần dự báo", ids, key="active_company")
    else:
        company_id = ids[0]
    return data[data.company_id.eq(company_id)].copy()


def import_controls():
    files = st.file_uploader("Tải báo cáo tài chính doanh nghiệp", type=["csv", "xls", "xlsx"], accept_multiple_files=True, key="financial_upload")
    st.caption("CSV / XLS / XLSX · Khuyến nghị báo cáo năm 2021–2025 và số dư 2020. Có ít năm hơn vẫn có thể dùng chiến lược tương thích.")
    with st.expander("Tiền tệ, đơn vị hoặc thông tin còn thiếu trong tệp"):
        cols = st.columns(2)
        currency = cols[0].selectbox("Tiền tệ nếu tệp thiếu", [None, "VND", "USD"], format_func=lambda v: v or "Chưa xác định")
        scale = cols[1].selectbox("Đơn vị nếu tệp thiếu", [None, 1, 1000, 1000000, 1000000000], format_func=lambda v: {None: "Chưa xác định", 1: "Đơn vị tiền", 1000: "Nghìn", 1000000: "Triệu", 1000000000: "Tỷ"}[v])
        company_id = cols[0].text_input("Mã doanh nghiệp nếu tệp thiếu")
        company_name = cols[1].text_input("Tên doanh nghiệp nếu tệp thiếu")
        locale = st.selectbox("Quy ước số", ["en", "vi"], format_func=lambda v: "1,234.56 (mẫu chuẩn / file VNM)" if v == "en" else "1.234,56 (Việt Nam)")
    with st.expander("Mẫu nhập và ánh xạ cột nâng cao"):
        st.write("Mỗi dòng trong mẫu là một kỳ báo cáo. Giữ nguyên dữ liệu thực; không điền năm thiếu bằng 0.")
        cols = st.columns(2)
        cols[0].download_button("Tải mẫu Excel", template_xlsx(), "FinSight_template.xlsx")
        cols[1].download_button("Tải mẫu CSV", template_csv(), "FinSight_template.csv")
        mapping_text = st.text_area("Ánh xạ cột (JSON, tùy chọn)", value="{}")
    if st.button("Đọc báo cáo và dự báo", type="primary", disabled=not files):
        try:
            mapping = json.loads(mapping_text)
            if not isinstance(mapping, dict):
                raise ValueError("Ánh xạ cần là JSON object.")
            with processing("Đang kiểm tra đầu vào"):
                frames, warnings = [], []
                for upload in files:
                    frame = import_statement(upload.getvalue(), upload.name, locale=locale,
                                             company_id=company_id or None, company_name=company_name or None,
                                             currency=currency, unit_scale=scale, mapping=mapping)
                    warnings.extend(frame.attrs.get("import_warnings", []))
                    frame.attrs = {}
                    frame["input_source_kind"] = "uploaded"
                    frames.append(frame)
                save_import(normalize(merge_records(pd.concat(frames, ignore_index=True))))
                st.session_state["import_warnings"] = warnings
            st.rerun()
        except (FinancialError, ValueError) as exc:
            st.error(str(exc))


def available_public(company):
    tickers = company.ticker.dropna().astype(str).unique() if "ticker" in company else []
    if len(tickers) != 1:
        return pd.DataFrame()
    public = find_public(tickers[0])
    owned = set(company[company.period_type.eq("annual")].fiscal_year)
    return public[~public.fiscal_year.isin(owned)].copy() if not public.empty else public


def blocked_result(company, plan):
    name = str(company.company_name.iloc[0])
    st.subheader(f"Chưa thể dự báo phá sản cho {name}")
    if not plan["annual_years"]:
        quarters = company[company.period_type.eq("quarterly")].sort_values(["fiscal_year", "fiscal_period"])
        periods = ", ".join(f"{r.fiscal_period}/{r.fiscal_year}" for r in quarters.itertuples())
        st.warning(f"Đã đọc {len(quarters)} báo cáo quý ({periods}), nhưng chưa có báo cáo năm dùng cho mô hình.")
        st.write("Bốn quý trong file không được coi là bốn năm. Cần báo cáo năm để tính đủ sáu chỉ số và dự báo cho năm sau năm tài chính cuối cùng.")
    elif plan["status"] == "models_unavailable":
        st.warning("Chưa có mô hình đã huấn luyện tương thích. Xem hướng dẫn thiết lập trong trang nghiên cứu.")
    else:
        st.warning(f"Chưa đủ đầu vào hợp lệ cho năm tài chính {plan['reference_year']}. App chưa tạo kết luận phá sản.")
        if plan["missing_ratios"]:
            st.write("Chỉ số cần bổ sung/kiểm tra: " + ", ".join(METRICS[r][0] for r in plan["missing_ratios"]) + ".")
    public = available_public(company)
    if not public.empty:
        ticker = str(public.ticker.iloc[0])
        start, end = int(public.fiscal_year.min()), int(public.fiscal_year.max())
        with st.container(border=True):
            st.subheader(f"Có thể bổ sung báo cáo năm {ticker}")
            st.write(f"Đã có nguồn công khai {ticker} {start}–{end} trong bộ dữ liệu thanhnp-uel v1.0.0. Chọn bổ sung để thử dự báo cho chính doanh nghiệp này.")
            st.caption("Chỉ thêm các kỳ năm đang thiếu; giữ nguyên báo cáo bạn đã tải. Các kỳ quý vẫn tách riêng và không trở thành đầu vào năm.")
            st.button(f"Bổ sung báo cáo năm {ticker} và dự báo", type="primary", on_click=add_public, args=(str(company.company_id.iloc[0]), ticker))
    with st.expander("Nếu muốn tự bổ sung báo cáo / kiểm tra lý do"):
        st.write("S1 dùng 1 năm chỉ số và số dư năm trước. S3 dùng 3 năm liên tiếp và số dư trước năm đầu. S5 dùng 5 năm liên tiếp và số dư trước năm đầu; ví dụ 2021–2025 với số dư 2020 để dự báo 2026.")
        st.write("Xác nhận tiền tệ, đơn vị và các mẫu số hợp lệ. Đổi năm tham chiếu trong tùy chọn nếu bạn muốn kiểm tra một năm lịch sử khác.")
        if plan["availability"]:
            for years, state in plan["availability"].items():
                st.write(f"S{years}: {state['reason']}")
    st.button("Xem phần tài chính hiện có", on_click=go_to, args=(PAGES[1],))


def choose_configuration(company, entries):
    version = st.session_state.get("input_revision", 0)
    annual = company[company.period_type.eq("annual") & company.data_origin.isin(["actual", "derived"])]
    years = sorted(annual.fiscal_year.unique().tolist(), reverse=True)
    if not years:
        return prediction_plan(company, entries, company.company_id.iloc[0]), None
    prefix = f"{version}_{company.company_id.iloc[0]}"
    with st.expander("Đổi mô hình, lịch sử đầu vào hoặc năm tham chiếu"):
        reference = st.selectbox("Năm tài chính cuối cùng", years, key=f"ref_{prefix}")
        plan = prediction_plan(company, entries, company.company_id.iloc[0], reference)
        if not plan["eligible_strategies"]:
            return plan, None
        strategies = sorted(plan["eligible_strategies"], reverse=True)
        strategy = st.radio("Số năm lịch sử đầu vào", strategies, format_func=lambda v: f"{v} năm", horizontal=True, key=f"strategy_{prefix}_{reference}")
        models = sorted([e for e in entries if e["strategy"] == strategy and e.get("availability") == "AVAILABLE"], key=lambda e: e["validation_metrics"]["average_precision"], reverse=True)
        model_id = st.radio("Mô hình phân loại", [e["model_id"] for e in models], format_func=lambda mid: MODEL_NAMES[next(e["algorithm"] for e in models if e["model_id"] == mid)], horizontal=True, key=f"model_{prefix}_{reference}_{strategy}")
        st.caption("Mặc định dùng lịch sử dài nhất đủ dữ liệu và mô hình có Average Precision validation cao nhất trong chiến lược đó. Validation nhỏ; đây không phải bảo đảm độ chính xác.")
    return plan, next(e for e in models if e["model_id"] == model_id)


def source_evidence(company, result):
    with st.expander("Đối chiếu 6 chỉ số và nguồn dùng cho dự báo"):
        ratios = calculate_ratios(company)
        used = ratios[ratios.period_type.eq("annual") & ratios.fiscal_year.between(*result["input_years"])]
        rows = []
        for ratio in RATIOS:
            row = {"Chỉ số": METRICS[ratio][0], "Đơn vị": METRICS[ratio][3]}
            row.update({str(int(r.fiscal_year)): formatted(getattr(r, ratio), ratio) for r in used.itertuples()})
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), hide_index=True, key="model_input_ratios")
        st.caption("Các giá trị này là đầu vào thực tế của mô hình. Không dùng tỷ lệ dự phóng, ước tính lịch sử hay các kỳ quý.")
        ratio = st.selectbox("Giải thích một chỉ số", RATIOS, format_func=lambda r: METRICS[r][0])
        st.write(tooltip(ratio))
        opening = result["input_years"][0] - 1
        sources = company[company.period_type.eq("annual") & company.fiscal_year.between(opening, result["input_years"][1])]
        st.dataframe(sources[["fiscal_year", "source_reference", "data_origin", "currency"]], hide_index=True, key="prediction_sources")
        st.caption(f"Số dư {opening} được dùng khi tính bình quân cho năm đầu của cửa sổ; không dùng số liệu sau {result['input_years'][1]}.")


def display_result(company, entry, result, entries, context):
    st.subheader(f"Kết quả dự báo phá sản · {result['company_name']} · năm {result['prediction_year']}")
    with st.container(border=True):
        if result["predicted_class"]:
            st.warning("Phát hiện tín hiệu rủi ro phá sản")
        else:
            st.success("Chưa phát hiện tín hiệu rủi ro phá sản")
        st.write(f"Dùng báo cáo năm **{result['input_years'][0]}–{result['input_years'][1]}** để phân loại cho **{result['prediction_year']}**, bằng **{MODEL_NAMES[result['algorithm']]}**.")
        cols = st.columns(2)
        cols[0].metric("Điểm rủi ro của mô hình", f"{result['score']:.4f}", help="Điểm đã hiệu chuẩn trên validation nguồn Mỹ; không phải xác suất phá sản Việt Nam đã được kiểm chứng.")
        cols[1].metric("Ngưỡng phát hiện rủi ro", f"{result['threshold']:.4f}", help="Điểm từ ngưỡng trở lên nhận nhãn rủi ro. Ngưỡng được chọn trên validation, không trên test.")
        st.caption("Đây là kết quả mô hình nghiên cứu học từ doanh nghiệp Mỹ 1999–2018, chưa được xác thực cho thị trường Việt Nam. Không phát hiện tín hiệu không đồng nghĩa doanh nghiệp chắc chắn an toàn.")
    used = company[company.period_type.eq("annual") & company.fiscal_year.between(*result["input_years"])]
    if "input_source_kind" in used and used.input_source_kind.eq("public_annual").any():
        st.caption("Nguồn đầu vào: báo cáo năm công khai thanhnp-uel v1.0.0; file quý bạn tải lên vẫn được giữ riêng. Các năm công khai không được suy ra từ file quý.")
    st.subheader("Vì sao mô hình cho kết quả này?")
    influential = [item for item in result["explanation"] if abs(item["score_difference"]) > 1e-8][:3]
    if influential:
        for item in influential:
            label = METRICS[item["ratio"]][0]
            direction = "cao hơn" if item["score_difference"] > 0 else "thấp hơn"
            st.write(f"• **{label} năm {item['financial_year']} = {formatted(item['actual_value'], item['ratio'])}**: trong phép thử thay riêng chỉ số này bằng trung vị dữ liệu huấn luyện, giá trị hiện tại gắn với điểm {direction} {abs(item['score_difference']):.4f}.")
    else:
        st.write("Phép thử thay từng chỉ số riêng lẻ bằng trung vị dữ liệu huấn luyện chưa tạo thay đổi đáng kể ở độ chính xác đang hiển thị. Có thể đối chiếu trực tiếp sáu chỉ số dưới đây.")
    st.caption("Đây là độ nhạy của mô hình đối với đầu vào, không phải bằng chứng chỉ số đó gây ra phá sản; các chênh lệch không cộng dồn thành tổng điểm.")
    source_evidence(company, result)
    st.button("Xem biểu đồ và báo cáo tài chính hỗ trợ", on_click=go_to, args=(PAGES[1],))
    with st.expander("So sánh các mô hình / chiến lược"):
        all_strategies = st.checkbox("So sánh cả các độ dài lịch sử tương thích", value=False)
        if st.button("So sánh mô hình"):
            plan = prediction_plan(company, entries, result["company_id"], result["prediction_year"] - 1)
            selected = [e for e in entries if e["strategy"] in plan["eligible_strategies"] and (all_strategies or e["strategy"] == result["strategy"])]
            with processing("Đang so sánh mô hình trên cùng dữ liệu"):
                results, unavailable = compare_models(company, selected, result["company_id"], result["prediction_year"] - 1)
            st.session_state["comparisons"] = (results, unavailable)
            st.session_state["comparison_context"] = (context, all_strategies)
        if st.session_state.get("comparison_context") == (context, all_strategies):
            results, unavailable = st.session_state["comparisons"]
            table = [{"Mô hình": MODEL_NAMES[r["algorithm"]], "Lịch sử": f"{r['strategy']} năm", "Năm dự báo": r["prediction_year"],
                      "Kết luận": "Phát hiện tín hiệu rủi ro" if r["predicted_class"] else "Chưa phát hiện tín hiệu", "Điểm mô hình": r["score"], "Ngưỡng": r["threshold"]} for r in results]
            st.dataframe(pd.DataFrame(table), hide_index=True, key="model_comparison")
            st.caption(f"{sum(r['predicted_class'] for r in results)}/{len(results)} mô hình phát hiện tín hiệu. Đồng thuận không phải xác suất; các điểm không được xác thực khả năng so sánh tại Việt Nam.")
            for issue in unavailable:
                st.warning(issue["model_id"] + ": " + issue["reason"])
    with st.expander("Chi tiết kỹ thuật và xuất kết quả"):
        st.json({"model_id": result["model_id"], "model_version": result["model_version"], "predicted_class": result["predicted_class"], "validation_metrics": entry["validation_metrics"], "limitations": result["limitations"], "global_importance": result["global_importance"], "logit_contributions": result["logit_contributions"]})
        st.download_button("Tải kết quả dự báo JSON", json.dumps(result, ensure_ascii=False, indent=2), "FinSight_prediction.json", mime="application/json")


def prediction_page():
    st.title("Dự báo phá sản năm kế tiếp")
    st.write("Nhập báo cáo để nhận kết luận của mô hình. Chỉ số và báo cáo chi tiết nằm phía sau kết quả để bạn đối chiếu.")
    records = st.session_state.get("records")
    if records is None:
        with st.container(border=True):
            import_controls()
        if (ROOT / "data/processed/vietnam_normalized.parquet").exists():
            st.button("Xem ví dụ VNM với báo cáo năm công khai", on_click=load_example)
        return
    with st.expander("Thay / bổ sung báo cáo hoặc sửa thông tin nhập"):
        import_controls()
    company = active_company()
    if company is None:
        return
    entries = registry()
    plan, entry = choose_configuration(company, entries)
    if entry is None:
        blocked_result(company, plan)
        return
    context = prediction_context(company, entry, str(company.company_id.iloc[0]), plan["reference_year"])
    if st.session_state.get("prediction_context") != context:
        with processing(f"Đang dự báo cho {plan['prediction_year']}"):
            result = predict_company(company, entry, str(company.company_id.iloc[0]), plan["reference_year"])
        st.session_state["prediction"] = result
        st.session_state["prediction_context"] = context
    display_result(company, entry, st.session_state["prediction"], entries, context)


def evidence_page():
    st.title("Cơ sở tài chính của dự báo")
    st.caption("Dùng trang này để đối chiếu kết quả, kiểm tra sáu chỉ số và xem báo cáo gốc. Dự báo phá sản vẫn là kết quả chính.")
    st.button("Quay lại dự báo phá sản", on_click=go_to, args=(PAGES[0],))
    company = active_company()
    if company is None:
        st.info("Chưa có báo cáo. Nhập dữ liệu tại trang Dự báo phá sản.")
        return
    # Do not chart unknown-unit quarters together with known-unit annual values.
    annual = company[company.period_type.eq("annual")]
    other = company[~company.period_type.eq("annual")]
    selected = company
    if not annual.empty and not other.empty:
        kind = st.radio("Loại báo cáo cần đối chiếu", ["Báo cáo năm dùng cho dự báo", "Các kỳ quý đã tải lên"], horizontal=True)
        selected = annual if kind.startswith("Báo cáo năm") else other
    tabs = st.tabs(["Sáu chỉ số & xu hướng", "Báo cáo & nguồn số liệu"])
    with tabs[0]:
        ratios_page(selected)
    with tabs[1]:
        overview_page(selected)
        with st.expander("Dữ liệu đã chuẩn hóa và nguồn"):
            st.dataframe(selected[["fiscal_year", "fiscal_period", "period_type", "source_reference", "currency"] + FIELDS[:9]], hide_index=True)
            for warning in validate(selected)["warnings"]:
                st.warning(warning)


def main():
    st.set_page_config(page_title="FinSight · Dự báo phá sản", page_icon="◈", layout="wide", initial_sidebar_state="expanded")
    if st.session_state.get("page") not in PAGES:
        st.session_state["page"] = PAGES[0]
    with st.sidebar:
        st.image(str(ROOT / "app/assets/logo.svg"), width=190)
        st.caption("Dự báo trước. Đối chiếu số liệu sau.")
        st.divider()
        page = st.radio("Điều hướng", PAGES, key="page", label_visibility="collapsed")
        st.divider()
        st.caption("Phân loại rủi ro phá sản · chân trời 1 năm")
    try:
        {PAGES[0]: prediction_page, PAGES[1]: evidence_page, PAGES[2]: research_page}[page]()
    except (FinancialError, RegistryError) as exc:
        st.error(str(exc))
