# Cách dùng FinSight để thực hiện phần dự báo phá sản

## Trường hợp file PNJ

Trong file PNJ, bảng cân đối kế toán có các năm 2022–2025. Bảng kết quả kinh doanh chỉ có các năm 2013, 2014, 2016 và 2017. Bảng tỷ số có sẵn cung cấp thông tin tham khảo. Để dự báo 2026 từ file tải lên theo S1, cần bổ sung báo cáo kết quả kinh doanh PNJ năm 2025 có **Giá vốn hàng bán** để tính vòng quay tồn kho và **Lợi nhuận sau thuế toàn doanh nghiệp** để tính ROE và ROA. Số dư cuối 2024 và 2025 đã có trong bảng cân đối kế toán. Cần xác nhận tiền tệ và đơn vị số tiền theo báo cáo nguồn trước khi chạy.

Chọn bản xuất CafeF đã có và tải thêm bản xuất kết quả kinh doanh năm 2025 trong cùng ô tải. Nếu app yêu cầu, mở **Thông tin bổ sung cho tệp** để xác nhận tiền tệ và đơn vị. App tự kiểm tra lại khi bạn thêm báo cáo hoặc cập nhật thông tin.

## Luồng sử dụng chung

Luồng chính: **nhập báo cáo → nhận dự báo năm kế tiếp → đọc lý do → đối chiếu chỉ số khi cần**. Ba mục bên trái là Dự báo phá sản, Cơ sở tài chính và Nghiên cứu mô hình.

1. Mở http://127.0.0.1:8501 và chọn tệp `.xls` xuất từ mục Báo cáo tài chính tóm tắt của CafeF. App tự đọc tệp.
2. Nếu cần, mở **Thông tin bổ sung cho tệp** để xác nhận tiền tệ, đơn vị số tiền, mã doanh nghiệp hoặc quy ước số.
3. Nếu tải bản VNM chỉ có bốn quý Q4/2025–Q3/2026, app hướng dẫn tải báo cáo năm của VNM từ CafeF. Để dự báo 2026 theo S1, cần đủ số liệu năm 2025 và số dư cuối 2024.
4. Khi đủ đầu vào, app tự hiển thị kết quả dự báo cho năm kế tiếp. Màn hình ghi rõ năm dự báo, lịch sử đầu vào, điểm mô hình và ngưỡng cảnh báo.
5. **Vì sao mô hình cho kết quả này?** chỉ ra các tỷ lệ/năm nhạy với mô hình. Mở **Đối chiếu 6 chỉ số và nguồn dùng cho dự báo** để kiểm tra giá trị, công thức và nguồn; không cần quay về một dashboard báo cáo để hiểu kết quả.
6. Khi cần, mở **Đổi mô hình, lịch sử đầu vào hoặc năm tham chiếu** để chọn SVM/MLP/Random Forest/Logistic Regression hoặc S1/S3/S5. Kết quả tự cập nhật và không cần tải lại tệp. Mở **So sánh các mô hình / chiến lược** để xem cùng đầu vào được các mô hình phân loại ra sao.
7. **Cơ sở tài chính** là phần phụ: xem biểu đồ sáu tỷ lệ hoặc báo cáo gốc, tách riêng nguồn năm dùng cho mô hình và các quý đã tải. **Nghiên cứu mô hình** trình bày dữ liệu huấn luyện, SMOTE/class/sample weights, metrics và backtesting phục vụ bảo vệ đồ án.

| Yêu cầu đề tài | Vị trí trong app |
|---|---|
| Phân loại phá sản trong năm kế tiếp | Kết quả chính: năm đầu vào cuối 2025 → năm dự báo 2026 |
| Current Ratio, Quick Ratio, Inventory Turnover, ROE, ROA, Debt-to-Equity | Mục đối chiếu sáu chỉ số ngay trong dự báo |
| BCTC ít nhất năm năm gần nhất | S5 dự báo 2026 cần báo cáo năm 2021–2025 cùng số dư 2020 từ các bản xuất CafeF |
| SVM, Neural Network, Ensemble Learning | Tùy chọn mô hình và bảng so sánh; pipeline được huấn luyện thật |
| Xử lý mất cân bằng | Đã thực hiện khi huấn luyện bằng SMOTE hoặc class/sample weights; xem cấu hình thực nghiệm trong Nghiên cứu mô hình |

Giới hạn học thuật: mô hình hiện học từ dữ liệu Mỹ 1999–2018; dữ liệu huấn luyện có nhãn chưa phủ 2021–2025 và chưa kiểm chứng cho Việt Nam. Nguồn VNM gần đây hỗ trợ đầu vào phân tích/dự báo thực nghiệm, không tự khắc phục khoảng thiếu nhãn huấn luyện. Dự án tập trung phá sản; chưa triển khai Credit Scoring hay hạng AAA/BBB.

Lệnh `python scripts/playwright_prediction.py` lưu ảnh kiểm thử cục bộ trong `experiments/local-qa/cafef-import/`. Quy trình sử dụng file PNJ và VNM thật để kiểm tra thông báo đầu vào, rồi dùng tệp năm giả lập dành cho kiểm thử để kiểm tra dự báo tự động.
