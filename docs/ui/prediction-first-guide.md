# Cách dùng FinSight để thực hiện phần dự báo phá sản

Luồng chính: **nhập báo cáo → nhận dự báo năm kế tiếp → đọc lý do → đối chiếu chỉ số khi cần**. Ba mục bên trái là Dự báo phá sản, Cơ sở tài chính và Nghiên cứu mô hình.

1. Mở http://127.0.0.1:8501, tải VNM_BCTC_Tom_Tat.xls rồi bấm **Đọc báo cáo và dự báo**.
2. File này có bốn quý Q4/2025–Q3/2026, chưa có báo cáo năm dùng cho mô hình. App chưa đưa ra kết luận phá sản từ các quý đó.
3. Bấm **Bổ sung báo cáo năm VNM và dự báo**. App thêm nguồn công khai VNM 2020–2025 đã có trong dự án, giữ nguyên file quý và các năm do bạn nhập. Năm 2020 cung cấp số dư đầu kỳ; chỉ số 2021–2025 là đầu vào S5 để dự báo 2026.
4. Đọc **Kết quả dự báo phá sản · VNM · năm 2026** trước. Kết luận có/chưa phát hiện tín hiệu là nhãn phân loại của mô hình. Điểm được so với ngưỡng; không phải xác suất phá sản Việt Nam đã được xác thực.
5. **Vì sao mô hình cho kết quả này?** chỉ ra các tỷ lệ/năm nhạy với mô hình. Mở **Đối chiếu 6 chỉ số và nguồn dùng cho dự báo** để kiểm tra giá trị, công thức và nguồn; không cần quay về một dashboard báo cáo để hiểu kết quả.
6. Khi cần, mở **Đổi mô hình, lịch sử đầu vào hoặc năm tham chiếu** để chọn SVM/MLP/Random Forest/Logistic Regression hoặc S1/S3/S5. Kết quả tự cập nhật và không cần tải lại tệp. Mở **So sánh các mô hình / chiến lược** để xem cùng đầu vào được các mô hình phân loại ra sao.
7. **Cơ sở tài chính** là phần phụ: xem biểu đồ sáu tỷ lệ hoặc báo cáo gốc, tách riêng nguồn năm dùng cho mô hình và các quý đã tải. **Nghiên cứu mô hình** trình bày dữ liệu huấn luyện, SMOTE/class/sample weights, metrics và backtesting phục vụ bảo vệ đồ án.

| Yêu cầu đề tài | Vị trí trong app |
|---|---|
| Phân loại phá sản trong năm kế tiếp | Kết quả chính: năm đầu vào cuối 2025 → năm dự báo 2026 |
| Current Ratio, Quick Ratio, Inventory Turnover, ROE, ROA, Debt-to-Equity | Mục đối chiếu sáu chỉ số ngay trong dự báo |
| BCTC ít nhất năm năm gần nhất | Ví dụ VNM dùng nguồn năm công khai 2021–2025 cùng số dư 2020; không nằm trong file quý bạn tải |
| SVM, Neural Network, Ensemble Learning | Tùy chọn mô hình và bảng so sánh; pipeline được huấn luyện thật |
| Xử lý mất cân bằng | Đã thực hiện khi huấn luyện bằng SMOTE hoặc class/sample weights; xem cấu hình thực nghiệm trong Nghiên cứu mô hình |

Giới hạn học thuật: mô hình hiện học từ dữ liệu Mỹ 1999–2018; dữ liệu huấn luyện có nhãn chưa phủ 2021–2025 và chưa kiểm chứng cho Việt Nam. Nguồn VNM gần đây hỗ trợ đầu vào phân tích/dự báo thực nghiệm, không tự khắc phục khoảng thiếu nhãn huấn luyện. Dự án tập trung phá sản; chưa triển khai Credit Scoring hay hạng AAA/BBB.

Ảnh thật của luồng đã kiểm tra nằm trong [thư mục bằng chứng](../../experiments/ui-prediction-first/). Ảnh chính:

- [File quý cần thêm báo cáo năm](../../experiments/ui-prediction-first/02-vnm-quarterly-needs-annual.png)
- [Kết quả dự báo VNM](../../experiments/ui-prediction-first/03-vnm-bankruptcy-prediction.png)
- [Sáu chỉ số và nguồn](../../experiments/ui-prediction-first/04-six-ratios-and-source.png)
- [So sánh bốn mô hình](../../experiments/ui-prediction-first/05-four-model-comparison.png)
- [Đổi sang SVM](../../experiments/ui-prediction-first/06-switched-to-svm.png)
