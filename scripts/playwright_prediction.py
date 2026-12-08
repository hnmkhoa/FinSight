"""Actual Chrome UI audit: VNM upload, explicit annual source, prediction and evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8501")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--output", default="experiments/ui-prediction-first")
    args = parser.parse_args()
    out = ROOT / args.output
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "VNM_BCTC_Tom_Tat.xls"
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    evidence = {"started_at_utc": datetime.now(timezone.utc).isoformat(), "url": args.url,
                "input": source.name, "input_sha256": before, "steps": [], "page_errors": [], "console_errors": []}
    evidence["ui_source_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in
                                    ["app/main.py", "app/prediction_view.py", "app/supporting_views.py", "src/finsight/workflow.py"]}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True, timeout=20000)
        evidence["browser"] = "Chrome " + browser.version
        context = browser.new_context(viewport={"width": 1440, "height": 1150}, device_scale_factor=1, locale="vi-VN", accept_downloads=True)
        page = context.new_page()
        page.set_default_timeout(25000)
        page.on("pageerror", lambda error: evidence["page_errors"].append(str(error)))
        page.on("console", lambda message: evidence["console_errors"].append(message.text) if message.type == "error" else None)

        def settle():
            expect(page.locator('[data-stale="true"]')).to_have_count(0)
            expect(page.get_by_test_id("stApp")).to_have_attribute("data-test-script-state", "notRunning")
            page.evaluate("async () => { await document.fonts.ready; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }")

        def capture(name, scroll_to=None):
            settle()
            if scroll_to:
                page.get_by_text(scroll_to, exact=True).evaluate("el => el.scrollIntoView({block:'start'})")
                page.get_by_test_id("stMain").evaluate("el => el.scrollTop = Math.max(0, el.scrollTop - 100)")
            else:
                page.get_by_test_id("stMain").evaluate("el => el.scrollTop = 0")
            path = out / f"{name}.png"
            page.screenshot(path=str(path), full_page=True, animations="disabled")
            (out / f"{name}.txt").write_text(page.locator("body").inner_text(), encoding="utf-8")
            evidence["steps"].append({"name": name, "screenshot": path.relative_to(ROOT).as_posix()})
            print("Captured", name, flush=True)

        def download_result(filename):
            page.get_by_text("Chi tiết kỹ thuật và xuất kết quả", exact=True).click()
            with page.expect_download() as event:
                page.get_by_role("button", name="Tải kết quả dự báo JSON", exact=True).click()
            path = out / filename
            event.value.save_as(path)
            result = json.loads(path.read_text(encoding="utf-8"))
            page.get_by_text("Chi tiết kỹ thuật và xuất kết quả", exact=True).click()
            return result

        try:
            page.goto(args.url, wait_until="domcontentloaded")
            expect(page.get_by_role("heading", name="Dự báo phá sản năm kế tiếp", exact=True)).to_be_visible()
            expect(page.get_by_role("button", name="Đọc báo cáo và dự báo", exact=True)).to_be_visible()
            expect(page.get_by_role("radio")).to_have_count(3)
            capture("01-prediction-entry")
            if args.probe:
                print(page.locator("body").inner_text(), flush=True)
                evidence["status"] = "PROBE_ONLY"
                return
            page.locator('input[type="file"]').set_input_files(str(source))
            expect(page.get_by_text(source.name, exact=True)).to_be_visible()
            page.get_by_role("button", name="Đọc báo cáo và dự báo", exact=True).click()
            expect(page.get_by_role("heading", name="Chưa thể dự báo phá sản cho VNM", exact=True)).to_be_visible()
            expect(page.get_by_text("Đã đọc 4 báo cáo quý", exact=False)).to_be_visible()
            settle()
            expect(page.get_by_text("Điểm rủi ro của mô hình", exact=True)).to_have_count(0)
            capture("02-vnm-quarterly-needs-annual")
            page.get_by_role("button", name="Bổ sung báo cáo năm VNM và dự báo", exact=True).click()
            expect(page.get_by_role("heading", name="Kết quả dự báo phá sản · VNM · năm 2026", exact=True)).to_be_visible()
            expect(page.get_by_text("Điểm rủi ro của mô hình", exact=True)).to_be_visible()
            capture("03-vnm-bankruptcy-prediction")
            result = download_result("VNM-prediction-default.json")
            assert result["company_id"] == "VNM" and result["prediction_year"] == 2026
            assert result["input_years"] == [2021,2025] and result["estimated_years"] == 0
            evidence["default_prediction"] = {key: result[key] for key in ["company_id", "model_id", "strategy", "prediction_year", "input_years", "predicted_class", "score", "threshold"]}
            page.get_by_text("Đối chiếu 6 chỉ số và nguồn dùng cho dự báo", exact=True).click()
            expect(page.get_by_text("Giải thích một chỉ số", exact=True)).to_be_visible()
            capture("04-six-ratios-and-source", "Đối chiếu 6 chỉ số và nguồn dùng cho dự báo")
            page.get_by_text("Đối chiếu 6 chỉ số và nguồn dùng cho dự báo", exact=True).click()
            page.get_by_text("So sánh các mô hình / chiến lược", exact=True).click()
            page.get_by_role("button", name="So sánh mô hình", exact=True).click()
            expect(page.get_by_text("mô hình phát hiện tín hiệu.", exact=False)).to_be_visible()
            capture("05-four-model-comparison", "So sánh các mô hình / chiến lược")
            # Verify a normal rerender does not discard comparison output.
            page.get_by_text("Đối chiếu 6 chỉ số và nguồn dùng cho dự báo", exact=True).click()
            settle()
            expect(page.get_by_text("mô hình phát hiện tín hiệu.", exact=False)).to_be_visible()
            page.get_by_text("Đối chiếu 6 chỉ số và nguồn dùng cho dự báo", exact=True).click()
            page.get_by_text("Đổi mô hình, lịch sử đầu vào hoặc năm tham chiếu", exact=True).click()
            settle()
            page.get_by_role("radiogroup", name="Mô hình phân loại", exact=True).get_by_text("SVM", exact=True).click()
            expect(page.get_by_role("radiogroup", name="Mô hình phân loại", exact=True).get_by_role("radio", name="SVM", exact=True)).to_be_checked()
            settle()
            switched = download_result("VNM-prediction-svm.json")
            assert switched["model_id"] == "s5_svm" and switched["company_id"] == "VNM"
            assert switched["input_years"] == result["input_years"]
            evidence["model_switch_without_upload"] = True
            capture("06-switched-to-svm")
            page.get_by_role("button", name="Xem biểu đồ và báo cáo tài chính hỗ trợ", exact=True).click()
            expect(page.get_by_role("heading", name="Cơ sở tài chính của dự báo", exact=True)).to_be_visible()
            expect(page.get_by_role("tab", name="Sáu chỉ số & xu hướng", exact=True)).to_be_visible()
            expect(page.locator('.js-plotly-plot .main-svg').first).to_be_visible()
            capture("07-supporting-annual-financials")
            page.get_by_text("Các kỳ quý đã tải lên", exact=True).click()
            page.get_by_role("tab", name="Báo cáo & nguồn số liệu", exact=True).click()
            expect(page.get_by_text("Đang hiển thị số dư/kỳ quý. Cần báo cáo năm để dự báo năm kế tiếp.", exact=True)).to_be_visible()
            capture("08-uploaded-quarters-preserved")
            page.get_by_role("button", name="Quay lại dự báo phá sản", exact=True).click()
            expect(page.get_by_role("heading", name="Kết quả dự báo phá sản · VNM · năm 2026", exact=True)).to_be_visible()
            page.get_by_test_id("stSidebar").get_by_text("Nghiên cứu mô hình", exact=True).click()
            expect(page.get_by_role("heading", name="Phòng nghiên cứu mô hình", exact=True)).to_be_visible()
            page.get_by_role("tab", name="Kết quả mô hình", exact=True).click()
            expect(page.locator('.js-plotly-plot .main-svg').first).to_be_visible()
            capture("09-model-research")
            evidence["status"] = "PASSED"
            evidence["source_unchanged"] = hashlib.sha256(source.read_bytes()).hexdigest() == before
            assert evidence["source_unchanged"]
            assert not evidence["page_errors"], evidence["page_errors"]
        except Exception as error:
            evidence["status"] = "FAILED"
            evidence["error"] = str(error)
            try:
                capture("failure")
            except Exception:
                page.screenshot(path=str(out / "failure.png"), full_page=True)
            raise
        finally:
            evidence["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
            (out / "browser-results.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
