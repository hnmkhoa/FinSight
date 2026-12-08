# Kiểm tra số liệu và luồng dự đoán VNM

Ngày kiểm tra: 08/12/2026, Windows CPython 3.14.6. Phạm vi là tính nhất quán giữa file gốc đang có, nguồn Parquet đã tải, công thức của FinSight và pipeline đã huấn luyện. Đây chưa phải kiểm toán báo cáo gốc hoặc kiểm chứng kết cục phá sản của VNM.

## Kết luận

**VNM đã chạy được từ upload đến dự đoán thật**, khi người dùng chủ động bổ sung báo cáo năm công khai. File `VNM_BCTC_Tom_Tat.xls` riêng lẻ có bốn quý nên vẫn phải bị chặn với mô hình năm. Dữ liệu năm 2020–2025 cung cấp đủ tỷ số 2021–2025 để dự đoán 2026 bằng S5.

Audit độc lập có **291 đối chiếu pass**, gồm 30 tỷ số và 12 pipeline, cùng hai JSON xuất qua trình duyệt. Có **một cảnh báo nguồn**: ROEA/ROAA tính sẵn trong XLS khác tỷ số tính từ nguồn năm riêng. Vì vậy trạng thái đầy đủ là `PASSED_WITH_SOURCE_LIMITATIONS`; không kết luận mọi nguồn tài chính đã khớp.

## Các lớp đối chiếu

| Lớp | Đã thực hiện |
|---|---|
| File quý gốc | Đọc HTML trực tiếp bằng BeautifulSoup; đối chiếu 36 số tiền thuộc 9 trường × 4 quý với trình nhập |
| Kỳ và metadata | Giữ bốn quý Q4-2025 → Q3-2026; tiền tệ/đơn vị chưa xác nhận; không đổi thành dữ liệu năm |
| Tỷ số quý | Tính độc lập Current, Quick, D/E cho bốn quý; ROE/ROA/vòng quay năm vẫn thiếu |
| Nguồn năm | Kiểm SHA256 Parquet theo provenance; đọc riêng 11 item mỗi năm 2020–2025 và đối chiếu bảng chuẩn hóa |
| Quan hệ kế toán | Kiểm tra tài sản − nợ − vốn chủ; kiểm tra doanh thu + chi phí giá vốn nguồn ≈ lợi nhuận gộp trước khi đổi dấu chi phí |
| Sáu công thức | Dùng Decimal tính lại 6 tỷ số × 5 năm, không gọi hàm tính của app để tạo giá trị kỳ vọng |
| Vector và suy luận | Tạo riêng vector 6/18/30 feature; so đúng thứ tự, điểm và phân loại của cả 12 artifact |
| Độc lập với quý | Đối chiếu suy luận chỉ có năm với suy luận sau ghép bốn quý; đầu vào năm và điểm không đổi trong dung sai số thực |
| Bản xuất UI | JSON RF/SVM chứa đúng 30 feature, VNM, lịch sử 2021–2025, năm dự đoán 2026 và kết quả thực tế |
| Bảo toàn file | SHA256 file VNM trước và sau không đổi |

So số thực dùng dung sai `rtol=1e-12`, `atol=1e-12` cho tỷ số/điểm; phép cộng cây song song có thể khác bit làm tròn cuối. Kiểm tra quan hệ kế toán dùng dung sai định nghĩa trong hợp đồng, không tuyên bố đẳng thức tuyệt đối hoặc kiểm toán bên ngoài.

## Sáu tỷ số năm đã đối chiếu

ROE/ROA trong bảng đã đổi sang % để dễ đọc; CSV và đầu vào mô hình lưu dưới dạng tỷ lệ.

| Năm | Current | Quick | Vòng quay tồn kho | ROE | ROA | D/E |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | 2,115598 | 1,718779 | 5,932599 | 30,598443% | 20,896277% | 0,487649 |
| 2022 | 2,061635 | 1,699902 | 5,858189 | 24,983241% | 16,849324% | 0,477386 |
| 2023 | 2,096769 | 1,739211 | 6,141826 | 26,589191% | 17,832558% | 0,503847 |
| 2024 | 2,034376 | 1,726305 | 6,126563 | 26,553016% | 17,550463% | 0,521768 |
| 2025 | 1,957917 | 1,588631 | 5,977336 | 26,645722% | 17,374428% | 0,546047 |

Nguồn số chính xác: [annual-ratios-verified.csv](../experiments/vnm-audit/annual-ratios-verified.csv). Công thức: [financial-formulas.md](financial-formulas.md).

Ví dụ đối chiếu ROE 2025 bằng số tiền VND từ nguồn năm công khai:

```text
LNST 2025            =  9.413.589.732.469 VND
Vốn chủ cuối 2024    = 36.174.402.829.663 VND
Vốn chủ cuối 2025    = 34.483.015.286.107 VND
Vốn chủ bình quân   = 35.328.709.057.885 VND
ROE = 9.413.589.732.469 / 35.328.709.057.885
    = 0,2664572237 ≈ 26,645722%
```

Đây là phép tính lại theo số liệu nguồn công khai đã ghim revision, không lấy LNST quý hoặc tỷ số ROEA tính sẵn trong file XLS.

## Chênh lệch với tỷ số tính sẵn trong XLS

| Năm | Tỷ số | File XLS tính sẵn | Tính lại từ nguồn năm công khai | Chênh lệch điểm phần trăm |
|---|---|---:|---:|---:|
| 2021 | ROEA / ROE | 29,38% | 30,598443% | +1,218443 |
| 2023 | ROEA / ROE | 25,34% | 26,589191% | +1,249191 |
| 2024 | ROEA / ROE | 25,96% | 26,553016% | +0,593016 |
| 2025 | ROEA / ROE | 30,67% | 26,645722% | −4,024278 |
| 2021 | ROAA / ROA | 19,75% | 20,896277% | +1,146277 |
| 2023 | ROAA / ROA | 16,85% | 17,832558% | +0,982558 |
| 2024 | ROAA / ROA | 17,06% | 17,550463% | +0,490463 |
| 2025 | ROAA / ROA | 17,65% | 17,374428% | −0,275572 |

Chưa đối chiếu được định nghĩa tử/mẫu số, phiên bản báo cáo và nguồn công bố của bảng tính sẵn. Không kết luận bên nào sai, không chỉnh công thức để khớp tùy ý và không dùng bảng tính sẵn thay số liệu năm. Cần báo cáo gốc và tài liệu phương pháp của nguồn XLS để giải quyết điểm này.

## Dự đoán và kiểm thử UI

Mặc định `s5_random_forest` trả điểm `0.00016054325989229372`, ngưỡng `0.4683245089210958`, nhãn 0 cho 2026. Chuyển sang `s5_svm` trả `0.0020359538856737137`, ngưỡng `0.11256391329766892`, nhãn 0. Hai điểm là đầu ra mô hình hiệu chỉnh trên cohort Mỹ; không diễn giải thành xác suất phá sản Việt Nam đã được xác nhận.

Chrome 158.0.8127.108 / Playwright 1.65.3 đã chạy lại chín bước: mở trang, upload thật, trạng thái quý chưa đủ, bổ sung năm, dự đoán, xem tỷ số/nguồn, so sánh, chuyển SVM và xem các mục phụ. Không có page error hoặc console error; file gốc giữ nguyên checksum. Mỗi bước có ảnh trong [ui-prediction-first](../experiments/ui-prediction-first/). Đây là desktop headless; chưa kiểm tra mobile hoặc hộp thoại chọn file của hệ điều hành.

## Lệnh đã chạy và bằng chứng

```powershell
.\.venv\Scripts\python.exe scripts/playwright_prediction.py
.\.venv\Scripts\python.exe scripts/audit_vnm.py --browser-exports
.\.venv\Scripts\python.exe scripts/verify_project.py --url http://127.0.0.1:8501
```

- [Audit JSON: 291 đối chiếu](../experiments/vnm-audit/audit.json).
- [Bản tổng hợp có thể đưa vào Git](../experiments/vnm-audit/summary.json). Audit chi tiết và ảnh/log UI được giữ cục bộ vì có thể chứa số liệu từ file riêng; trên checkout mới cần nguồn được phép sử dụng và chạy lại các lệnh trên để tạo bằng chứng đầy đủ.
- [Kết quả browser và SHA256 mã UI](../experiments/ui-prediction-first/browser-results.json).
- [JSON mặc định RF](../experiments/ui-prediction-first/VNM-prediction-default.json) và [JSON SVM](../experiments/ui-prediction-first/VNM-prediction-svm.json).
- [Kiểm tra tổng hợp](../experiments/verification.json): 47 tests pass, artifact/metrics, compile, dependency và HTTP health.

Không thay raw, công thức, schema feature, model, calibrator hay ngưỡng trong đợt này. Hai integration test mới chạy audit nguồn thật, dùng thư mục tạm để không ghi đè bằng chứng chính; sẽ skip trên checkout không có các nguồn riêng/công khai/model cần thiết. Chưa tái huấn luyện vì hợp đồng tài chính và feature không thay đổi.

Hướng dẫn đầy đủ: [GUIDELINE_VI.md](../GUIDELINE_VI.md).
