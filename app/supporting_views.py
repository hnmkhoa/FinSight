"""Supporting financial evidence and academic research views, secondary to predictions."""
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from finsight.contracts import ROOT, RATIOS, METRICS, tooltip
from finsight.financial import calculate_ratios, validate
from finsight.trends import estimate_history, forecast_ratios
from finsight.prediction import registry
COLORS = ["#0F766E", "#1D4E89", "#7856A6", "#D18A29"]
PERIOD_COLUMNS = {
    "fiscal_year": st.column_config.NumberColumn("Năm tài chính", format="%d", help="Năm của báo cáo dùng để tính chỉ số, chẳng hạn báo cáo 2025 làm đầu vào dự báo 2026."),
    "fiscal_period": st.column_config.TextColumn("Kỳ báo cáo", help="FY là cả năm. Q1 đến Q4 là từng quý."),
    "period_type": st.column_config.TextColumn("Loại kỳ", help="Báo cáo năm dùng cho mô hình phân loại năm kế tiếp. Báo cáo quý phục vụ đối chiếu tài chính."),
    "source_reference": st.column_config.TextColumn("Tệp nguồn", help="Tên các báo cáo hợp nhất thành dòng này."),
    "currency": st.column_config.TextColumn("Tiền tệ", help="Loại tiền tệ của số liệu. Các kỳ dùng để tính bình quân cần cùng tiền tệ."),
}
AMOUNT_HELP = {
    "current_assets": ("Tài sản ngắn hạn", "Tài sản dự kiến chuyển thành tiền hoặc sử dụng trong ngắn hạn. Dùng để tính thanh toán hiện hành và thanh toán nhanh."),
    "current_liabilities": ("Nợ ngắn hạn", "Các nghĩa vụ phải trả trong ngắn hạn. Là mẫu số của hai chỉ số thanh khoản."),
    "inventory": ("Hàng tồn kho", "Giá trị hàng tồn cuối kỳ. Dùng cho thanh toán nhanh và vòng quay tồn kho."),
    "total_assets": ("Tổng tài sản", "Giá trị toàn bộ tài sản cuối kỳ. Bình quân đầu và cuối năm là mẫu số của ROA."),
    "total_liabilities": ("Tổng nợ phải trả", "Toàn bộ nghĩa vụ nợ cuối kỳ. Là tử số của tỷ lệ nợ trên vốn chủ."),
    "equity": ("Vốn chủ sở hữu", "Phần tài sản thuộc về chủ sở hữu sau khi trừ nợ. Dùng để tính ROE và nợ trên vốn chủ."),
    "revenue": ("Doanh thu thuần", "Doanh thu sau các khoản giảm trừ. Cột này giúp đối chiếu báo cáo tài chính."),
    "cost_of_goods_sold": ("Giá vốn hàng bán", "Chi phí của hàng đã bán trong kỳ. Là tử số của vòng quay tồn kho."),
    "net_income": ("Lợi nhuận sau thuế", "Lợi nhuận sau thuế của toàn doanh nghiệp. Là tử số của ROE và ROA."),
}

def json_file(relative, fallback=None):
    path = ROOT / relative
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else fallback


def formatted(value, ratio=None):
    if pd.isna(value):
        return "Chưa đủ dữ liệu"
    if ratio in ("roe", "roa"):
        return f"{value * 100:,.2f}%"
    return f"{value:,.2f}" if ratio else f"{value:,.0f}"


def score_percent(value, suffix="%"):
    percent = value * 100
    gap = "" if suffix == "%" else " "
    if 0 < percent < 0.01:
        return f"<0,01{gap}{suffix}"
    return f"{percent:.2f}".replace(".", ",") + gap + suffix


def ratio_table(frame, *period_fields):
    values = frame[[*period_fields, *RATIOS]].copy()
    columns = dict(PERIOD_COLUMNS)
    for ratio in RATIOS:
        name, label, _, unit, _ = METRICS[ratio]
        title = f"{name} (%)" if unit == "%" else f"{label} ({unit})"
        if unit == "%":
            values[ratio] *= 100
        columns[ratio] = st.column_config.NumberColumn(
            title, format="%.2f%%" if unit == "%" else "%.2f",
            help=tooltip(ratio) + "\n\nMô hình kết hợp chỉ số này với các tỷ lệ và năm khác. Xem phần giải thích của dự báo để biết mức thay đổi điểm khi thử thay riêng giá trị.",
        )
    if "calculation_notes" in frame:
        values["calculation_notes"] = frame.calculation_notes
        columns["calculation_notes"] = st.column_config.TextColumn("Ghi chú tính toán", help="Giải thích các chỉ số còn thiếu hoặc cần thận trọng khi đọc.")
    st.dataframe(values, column_config=columns, hide_index=True)


def financial_table(frame, *period_fields):
    scale, unit = display_unit(frame)
    st.caption(f"Đơn vị số tiền · {unit}. Các khoản mục dùng để tính tỷ số hoặc đối chiếu nguồn.")
    values = frame[[*period_fields, *AMOUNT_HELP]].copy()
    columns = dict(PERIOD_COLUMNS)
    for field, (label, help_text) in AMOUNT_HELP.items():
        values[field] = values[field] / scale
        columns[field] = st.column_config.NumberColumn(label, format="localized", step=0.01, help=f"{help_text} Đơn vị hiển thị · {unit}.")
    st.dataframe(values, column_config=columns, hide_index=True)


def display_unit(frame):
    currency = frame.currency.dropna().unique()
    if len(currency) != 1 or ("unit_confirmed" in frame and not frame.unit_confirmed.all()):
        return 1, "đơn vị nguồn chưa xác nhận"
    maximum = frame[["total_assets", "revenue"]].abs().max().max()
    if currency[0] == "VND" and maximum >= 1e9:
        return 1e9, "tỷ VND"
    if currency[0] == "USD" and maximum >= 1e6:
        return 1e6, "triệu USD"
    return 1, str(currency[0])


def chart_layout(fig, title, y_title=None):
    fig.update_layout(title=title, template="plotly_white", height=365,
                      margin=dict(l=12, r=12, t=55, b=25), font=dict(color="#142C43", size=14),
                      colorway=COLORS, legend=dict(orientation="h", y=-.2),
                      xaxis=dict(title=None, dtick=1, showgrid=False), yaxis=dict(title=y_title, gridcolor="#EDF1F4"))
    return fig


def metric_cards(ratios):
    latest = ratios.sort_values(["fiscal_year", "fiscal_period"]).iloc[-1]
    for start in (0, 3):
        cols = st.columns(3)
        for col, ratio in zip(cols, RATIOS[start:start + 3]):
            with col:
                with st.container(border=True):
                    st.metric(METRICS[ratio][0], formatted(latest[ratio], ratio), help=tooltip(ratio))
    if latest.calculation_notes:
        st.caption(latest.calculation_notes)


def overview_page(company):
    st.subheader("Tổng quan doanh nghiệp")
    annual = company[company.period_type == "annual"].sort_values("fiscal_year")
    display = annual if not annual.empty else company.sort_values(["fiscal_year", "fiscal_period"])
    latest = display.iloc[-1]
    st.subheader(str(latest.company_name))
    scale, unit_label = display_unit(display)
    st.caption(f"{latest.company_id} · {int(display.fiscal_year.min())}–{int(display.fiscal_year.max())} · {unit_label}")
    cols = st.columns(4)
    for col, field, label in zip(cols, ["revenue", "net_income", "total_assets", "equity"], ["Doanh thu thuần", "Lợi nhuận sau thuế", "Tổng tài sản", "Vốn chủ sở hữu"]):
        with col, st.container(border=True):
            st.metric(label, formatted(latest[field] / scale, "amount"), help=f"Đơn vị hiển thị: {unit_label}. Số gốc giữ nguyên trong dữ liệu.")
    if annual.empty:
        st.info("Đang hiển thị số dư/kỳ quý. Cần báo cáo năm để dự báo năm kế tiếp.")
    display = display.copy()
    display["period"] = display.fiscal_year.astype(str) + " " + display.fiscal_period
    if not annual.empty:
        display = display.set_index("fiscal_year").reindex(range(int(annual.fiscal_year.min()), int(annual.fiscal_year.max()) + 1)).reset_index()
        display["period"] = display.fiscal_year.astype(str)
    fig = go.Figure()
    for field, label in [("revenue", "Doanh thu thuần"), ("net_income", "Lợi nhuận sau thuế")]:
        fig.add_trace(go.Bar(x=display.period, y=display[field] / scale, name=label))
    left_chart, right_chart = st.columns(2)
    left_chart.plotly_chart(chart_layout(fig, "Doanh thu và lợi nhuận", unit_label), width="stretch")
    chart_ratios = calculate_ratios(company)
    if not annual.empty:
        r = chart_ratios[chart_ratios.period_type.eq("annual")].set_index("fiscal_year").reindex(display.fiscal_year).reset_index()
        ratio_fig = go.Figure()
        for ratio in ["roe", "roa"]:
            ratio_fig.add_trace(go.Scatter(x=r.fiscal_year, y=r[ratio] * 100, name=METRICS[ratio][0], mode="lines+markers", connectgaps=False))
        right_chart.plotly_chart(chart_layout(ratio_fig, "Khả năng sinh lời", "%"), width="stretch")
    else:
        right_chart.info("Chưa có ROE/ROA năm. Số liệu quý được giữ riêng.")
    st.subheader("Sáu chỉ số cốt lõi")
    metric_cards(chart_ratios[chart_ratios.period_type.eq("annual")] if not annual.empty else chart_ratios)
    with st.expander("Cơ cấu tài chính và chất lượng dữ liệu"):
        fig = go.Figure()
        for field, label in [("total_assets", "Tài sản"), ("total_liabilities", "Nợ phải trả"), ("equity", "Vốn chủ")]:
            fig.add_trace(go.Scatter(x=display.period, y=display[field] / scale, name=label, mode="lines+markers", connectgaps=False))
        st.plotly_chart(chart_layout(fig, "Tài sản, nợ và vốn", unit_label), width="stretch")
        for warning in validate(company)["warnings"]:
            st.warning(warning)
    prediction = st.session_state.get("prediction")
    if prediction and prediction["company_id"] == latest.company_id:
        st.info(f"Dự báo đã chạy: {prediction['prediction_year']} · {'Phát hiện rủi ro' if prediction['predicted_class'] else 'Chưa phát hiện rủi ro'} · {prediction['model_id']}")


def ratios_page(company):
    st.subheader("Chỉ số tài chính")
    ratios = calculate_ratios(company)
    annual = ratios[ratios.period_type == "annual"].copy()
    if annual.empty:
        st.info("Báo cáo quý chỉ hỗ trợ các tỷ số số dư. Không trộn kỳ quý vào biểu đồ tỷ lệ và dự phóng năm.")
        metric_cards(ratios)
        st.caption("Current Ratio, Quick Ratio và Debt-to-Equity dùng số dư cuối quý. ROE, ROA và vòng quay theo định nghĩa năm cần báo cáo năm cùng số dư đầu kỳ.")
        quarterly = ratios[ratios.period_type.eq("quarterly")].sort_values(["fiscal_year", "fiscal_period"]).copy()
        if not quarterly.empty:
            quarterly["period"] = quarterly.fiscal_period + "/" + quarterly.fiscal_year.astype(str)
            cols = st.columns(2)
            for col, ratio_group, title in [(cols[0], ["current_ratio", "quick_ratio"], "Thanh khoản theo quý"), (cols[1], ["debt_to_equity"], "Nợ trên vốn chủ theo quý")]:
                figure = go.Figure()
                for ratio in ratio_group:
                    figure.add_trace(go.Scatter(x=quarterly.period, y=quarterly[ratio], name=METRICS[ratio][0], mode="lines+markers", connectgaps=False))
                col.plotly_chart(chart_layout(figure, title, "lần"), width="stretch")
        with st.expander("Xem giá trị từng kỳ"):
            ratio_table(ratios, "fiscal_year", "fiscal_period")
        return
    cols = st.columns(3)
    show_estimates = cols[0].toggle("Hiện ước tính lịch sử", value=False)
    show_forecast = cols[1].toggle("Hiện dự phóng năm kế tiếp", value=True)
    allow_two = cols[2].toggle("Cho phép kịch bản chỉ có 2 điểm", value=False)
    st.caption("Đường liền: thực tế · nét đứt xám: ước tính · nét đứt xanh: dự phóng. Ước tính và dự phóng chỉ phục vụ trực quan, không đi vào mô hình phá sản.")
    estimate = estimate_history(annual) if show_estimates else pd.DataFrame()
    forecast = forecast_ratios(annual, allow_two=allow_two)
    min_year = int(annual.fiscal_year.min()) - (2 if show_estimates else 0)
    max_year = int(annual.fiscal_year.max()) + int(show_forecast)
    period = st.slider("Khoảng năm hiển thị", min_value=min_year, max_value=max_year, value=(min_year, max_year)) if min_year < max_year else (min_year, max_year)
    for index, ratio in enumerate(RATIOS):
        if index % 2 == 0:
            columns = st.columns(2)
        with columns[index % 2]:
            factor = 100 if ratio in ("roe", "roa") else 1
            d = annual.set_index("fiscal_year").reindex(range(int(annual.fiscal_year.min()), int(annual.fiscal_year.max()) + 1)).reset_index()
            fig = go.Figure(go.Scatter(x=d.fiscal_year, y=d[ratio] * factor, name="Thực tế", mode="lines+markers", connectgaps=False, line=dict(color=COLORS[0])))
            if not estimate.empty:
                e = estimate[estimate.ratio == ratio]
                if not e.empty:
                    fig.add_trace(go.Scatter(x=e.fiscal_year, y=e.value * factor, name="Ước tính lịch sử", mode="lines+markers", line=dict(color="#8A95A2", dash="dash"), marker_symbol="diamond-open"))
            f = forecast[forecast.ratio == ratio].iloc[0]
            if show_forecast and pd.notna(f.value):
                last = annual[["fiscal_year", ratio]].dropna().iloc[-1]
                fig.add_trace(go.Scatter(x=[last.fiscal_year, f.fiscal_year], y=[last[ratio] * factor, f.value * factor], name="Dự phóng 1 năm", mode="lines+markers", line=dict(color=COLORS[2], dash="dash"), marker_symbol="diamond"))
            fig.update_xaxes(range=[period[0] - .15, period[1] + .15])
            st.plotly_chart(chart_layout(fig, f"{METRICS[ratio][0]} · {METRICS[ratio][1]}", METRICS[ratio][3]), width="stretch", key=f"ratio_chart_{ratio}")
            with st.expander(f"Thông tin {METRICS[ratio][0]}"):
                st.write(tooltip(ratio))
                st.write(f"Dự phóng: {f.status} · {f.observations} điểm năm thực tế. Linear Regression chỉ dự phóng năm {int(f.fiscal_year)}.")
                if pd.notna(f.historical_mae):
                    st.write(f"MAE backtest cuốn chiếu trên lịch sử hiện có: {f.historical_mae * factor:,.4f} {METRICS[ratio][3]}.")
    with st.expander("Giá trị, đầu vào và ghi chú tính toán"):
        st.caption("Sáu chỉ số theo năm. Di chuột lên tiêu đề cột để xem công thức và vai trò của chỉ số.")
        ratio_table(annual, "fiscal_year")
        financial_table(annual, "fiscal_year")


def performance_tab(entries):
    runs = json_file("experiments/configurations.json", [])
    if not entries:
        st.info("Chưa có kết quả thực nghiệm. Chạy scripts/train_models.py.")
        return
    strategy = st.selectbox("Chiến lược nghiên cứu", [1, 3, 5], format_func=lambda x: f"S{x}")
    selected = [e for e in entries if e["strategy"] == strategy]
    table = pd.DataFrame([{"model_id": e["model_id"], "algorithm": e["algorithm"], "imbalance": e["imbalance"], **{key: value for key, value in e["test_metrics"].items() if key != "confusion_matrix"}} for e in selected])
    fig = px.bar(table, x="algorithm", y=["average_precision", "recall", "f1"], barmode="group", color_discrete_sequence=COLORS)
    st.plotly_chart(chart_layout(fig, "Kết quả trên tập test độc lập", "Giá trị chỉ số"), width="stretch")
    st.dataframe(table, hide_index=True)
    selected_id = st.selectbox("Xem chi tiết mô hình", [e["model_id"] for e in selected])
    entry = next(e for e in selected if e["model_id"] == selected_id)
    c1, c2 = st.columns(2)
    matrix = np.array(entry["test_metrics"]["confusion_matrix"])
    c1.plotly_chart(chart_layout(go.Figure(go.Heatmap(z=matrix, x=["Dự đoán 0", "Dự đoán 1"], y=["Thực tế 0", "Thực tế 1"], text=matrix, texttemplate="%{text}", colorscale="Teal")), "Confusion matrix"), width="stretch")
    curve = entry["test_curves"]["precision_recall"]
    c2.plotly_chart(chart_layout(go.Figure(go.Scatter(x=curve["recall"], y=curve["precision"], mode="lines", name="PR")), "Precision–Recall", "Precision").update_xaxes(title="Recall", dtick=None), width="stretch")
    with st.expander("ROC, hiệu chuẩn, baseline và cấu hình thực nghiệm"):
        curve = entry["test_curves"]["roc"]
        st.plotly_chart(chart_layout(go.Figure(go.Scatter(x=curve["fpr"], y=curve["tpr"], mode="lines")), "ROC", "True Positive Rate").update_xaxes(title="False Positive Rate", dtick=None), width="stretch")
        c = entry["test_curves"]["calibration"]
        fig = go.Figure(go.Scatter(x=c["mean_predicted"], y=c["observed_fraction"], mode="lines+markers", name="Mô hình"))
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", name="Tham chiếu lý tưởng", line=dict(dash="dash")))
        st.plotly_chart(chart_layout(fig, "Reliability diagram", "Tỷ lệ dương quan sát").update_xaxes(title="Điểm hiệu chuẩn trung bình", dtick=None), width="stretch")
        st.json({k: entry[k] for k in ["validation_metrics", "majority_test_baseline", "calibration", "periods", "hyperparameters", "training_seconds", "test_inference_seconds"]})
        methods = st.multiselect("Lọc cách xử lý mất cân bằng", ["original", "smote", "weighted"], default=["original", "smote", "weighted"])
        algorithms = st.multiselect("Lọc thuật toán", sorted({e["algorithm"] for e in selected}), default=sorted({e["algorithm"] for e in selected}))
        filtered = [r for r in runs if r["strategy"] == strategy and r["imbalance"] in methods and r["algorithm"] in algorithms]
        st.dataframe(pd.json_normalize(filtered), hide_index=True)


def backtest_tab():
    report = json_file("experiments/backtesting.json")
    if not report:
        st.info("Chưa có backtest. Chạy scripts/backtest.py sau huấn luyện.")
        return
    st.warning("Nhãn nghiên cứu từ nguồn tác giả; chưa xác minh độc lập hồ sơ tòa án. Các ca này nằm trong tập test đã cố định, không phải bộ kiểm chứng ngoài mới. Chưa có ca phá sản Việt Nam được xác minh.")
    cases = report["cases"]
    case_id = st.selectbox("Ca lịch sử ẩn danh", [c["company_id"] for c in cases])
    case = next(c for c in cases if c["company_id"] == case_id)
    st.write(f"Chỉ dùng dữ liệu đến {case['reference_year']} · dự báo {case['target_year']} · nhãn quan sát từ nguồn: {case['observed_label']}")
    st.caption(case["outcome_source"] + " · " + case["cutoff"])
    st.dataframe(pd.DataFrame([{k: p[k] for k in ["model_id", "strategy", "predicted_class", "score", "threshold", "correct"]} for p in case["predictions"]]), hide_index=True)
    path = ROOT / "data/processed/american_normalized.parquet"
    if path.exists():
        history = pd.read_parquet(path, filters=[("company_id", "==", case_id)])
        history = history[history.fiscal_year <= case["reference_year"]].tail(6)
        fig = go.Figure()
        for field in ["revenue", "net_income"]:
            fig.add_trace(go.Scatter(x=history.fiscal_year, y=history[field], name=field, mode="lines+markers", connectgaps=False))
        st.plotly_chart(chart_layout(fig, "Tài chính trước năm kết quả", "USD"), width="stretch")
    with st.expander("Phương pháp chọn ca và bằng chứng"):
        st.write(report["selection_policy"])
        st.json({k: v for k, v in case.items() if k != "predictions"})


def research_page():
    st.title("Phòng nghiên cứu mô hình")
    st.caption("Dữ liệu thật, kết quả thực nghiệm đã chạy và giới hạn có thể kiểm tra.")
    entries = registry()
    tabs = st.tabs(["Dataset", "Kết quả mô hình", "So sánh chiến lược", "Backtesting", "Kiến thức mô hình"])
    with tabs[0]:
        profile = json_file("data/metadata/dataset_profile.json")
        if profile:
            st.subheader("American Companies Bankruptcy · nguồn dự phòng")
            cols = st.columns(3)
            cols[0].metric("Dòng tài chính gốc", f"{profile['raw_rows']:,}")
            cols[1].metric("Mã doanh nghiệp ẩn danh", f"{profile['raw_companies']:,}")
            cols[2].metric("Nhãn nguồn đối chiếu", f"{profile['label_linkage']['matched']:,}")
            st.write("Dữ liệu Mỹ 1999–2018; nhãn nguồn tại năm tham chiếu dự báo phá sản năm tiếp theo. Không dịch nhãn thêm lần nữa. Trạng thái lặp trên CSV thô không được dùng trực tiếp làm nhãn năm.")
            st.dataframe(pd.DataFrame([{"strategy": key, **{k: v for k, v in value.items() if k != "splits"}} for key, value in profile["strategies"].items()]), hide_index=True)
            st.warning("Chưa đáp ứng dữ liệu huấn luyện 5 năm hoàn tất gần nhất 2021–2025. Dữ liệu Việt Nam gần đây chỉ hỗ trợ phân tích, chưa có nhãn phá sản phù hợp.")
            with st.expander("Chất lượng, nguồn và hạn chế"):
                st.json({k: profile[k] for k in ["raw_missing", "normalized_quality", "limitations", "vietnam", "splits"]})
            st.markdown("[Kho dữ liệu Mỹ](https://github.com/sowide/bankruptcy_dataset) · [Bài báo nguồn](https://www.mdpi.com/1999-5903/14/8/244) · [Dữ liệu Việt Nam](https://huggingface.co/datasets/thanhnp-uel/vietnam-listed-companies-financial-statements)")
        else:
            st.info("Chưa có profile. Chạy scripts/download_data.py và scripts/prepare_data.py.")
    with tabs[1]:
        performance_tab(entries)
    with tabs[2]:
        matched = json_file("experiments/matched_cohort.json")
        if matched:
            st.write(f"So sánh cùng {matched['n']:,} công ty/năm test đủ điều kiện cho cả ba chiến lược.")
            frame = pd.DataFrame([{"algorithm": r["algorithm"], "strategy": f"S{r['strategy']}", **r["metrics"]} for r in matched["results"]])
            fig = px.bar(frame, x="algorithm", y="average_precision", color="strategy", barmode="group", color_discrete_sequence=COLORS)
            st.plotly_chart(chart_layout(fig, "Average Precision · cùng cohort", "Average Precision"), width="stretch")
            st.dataframe(frame.drop(columns="confusion_matrix"), hide_index=True)
            st.caption("So sánh trên cohort riêng của từng chiến lược nằm trong tab Kết quả mô hình. Không kết luận cửa sổ dài hơn tốt hơn khi khác quần thể đánh giá.")
        else:
            st.info("Chưa có kết quả so sánh cohort.")
    with tabs[3]:
        backtest_tab()
    with tabs[4]:
        knowledge = ROOT / "docs/model-knowledge-vi.md"
        if knowledge.exists():
            st.markdown(knowledge.read_text(encoding="utf-8"))
        st.caption("Kết quả thực nghiệm của từng mô hình nằm trong tab Kết quả mô hình; không cố định sẵn thứ hạng.")
