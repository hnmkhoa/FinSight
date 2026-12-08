### Phân loại và hồi quy

Supervised Learning học từ ví dụ có nhãn. Binary Classification chọn nhãn 0/1; ở đây là nhãn phá sản năm kế tiếp do nguồn nghiên cứu cung cấp. Regression dự đoán số; FinSight dùng Linear Regression dự phóng từng tỷ lệ tài chính, độc lập với phân loại phá sản.

Feature Engineering chuyển báo cáo thành sáu tỷ lệ. S1/S3/S5 là một/ba/năm năm lịch sử, luôn dự báo **một năm sau cùng**. ROA, ROE và vòng quay tồn kho cần số dư đầu kỳ từ năm trước. Ước tính được gắn nhãn riêng, không thay thế năm thực tế trong mô hình.

### Logistic Regression

**Vấn đề:** cần ranh giới dễ giải thích. **Ý tưởng:** cộng các đặc trưng có trọng số rồi đưa qua sigmoid. Ví dụ lọc thư rác từ số từ khóa và số đường liên kết. **Toán:** z = b + Σwᵢxᵢ; p = 1/(1+exp(−z)). **Học:** giảm Log Loss cùng regularization L2. **Dự đoán:** so điểm sau hiệu chuẩn với ngưỡng validation. **Trong FinSight:** tỷ lệ theo từng năm được clip và scale trên training; có đóng góp logit riêng. **Giới hạn:** quan hệ tuyến tính trên log-odds có thể bỏ qua tương tác; hệ số không chứng minh nhân quả. **Kết quả thật:** xem cấu hình đã chọn, AP và Recall trong tab Kết quả mô hình.

### Support Vector Machine — SVM

**Vấn đề:** tìm biên phân chia hai lớp. **Ý tưởng:** tối đa khoảng cách tới những điểm gần biên nhất, gọi là support vectors. Ví dụ phân loại trái cây theo kích thước và độ ngọt. **Toán:** cân bằng biên và lỗi bằng C; RBF kernel là exp(−γ‖x−x′‖²). **Học:** tối ưu biên trên đặc trưng đã scale; class weights thay mức phạt lớp hiếm. **Dự đoán:** decision score là điểm biên, không phải xác suất. **Trong FinSight:** RBF, C=1, gamma=scale, sau đó sigmoid fit trên phần validation riêng. **Giới hạn:** nhạy scale/kernel và dịch chuyển thị trường; ít ca hiệu chuẩn không bảo đảm xác suất tin cậy. **Kết quả thật:** xem AP, ROC-AUC, confusion matrix và PR curve trong tab kết quả.

### Random Forest

**Vấn đề:** tài chính có nhiều tương tác phi tuyến. **Ý tưởng:** tổng hợp nhiều cây quyết định, như nhiều bộ quy tắc cùng phân loại trái cây. **Toán:** tách nút để giảm Gini Impurity (1 − Σpₖ²); tổng hợp dự đoán. **Học:** bagging lấy mẫu bootstrap và chọn ngẫu nhiên đặc trưng. **Dự đoán:** trung bình các cây. **Trong FinSight:** 100 cây, tối đa sâu 8, ít nhất 5 mẫu/lá; thử original, SMOTE, class_weight. **Giới hạn:** global importance có thiên lệch, không giải thích nhân quả từng công ty. **Kết quả thật:** chọn bằng validation AP; test Recall có thể thấp dù validation AP cao.

### Neural Network — MLP

**Vấn đề:** học quan hệ phi tuyến khó viết thành quy tắc. **Ý tưởng:** các lớp neuron học phép biến đổi liên tiếp, như nhận dạng chữ số từ đặc trưng ảnh. **Toán:** h = ReLU(Wx+b); đầu ra nhị phân dùng sigmoid. **Học:** backpropagation/Adam giảm loss; regularization và early stopping hạn chế quá khớp. **Dự đoán:** truyền qua các lớp, hiệu chuẩn rồi áp ngưỡng. **Trong FinSight:** hai lớp ẩn 32/16, tối đa 200 vòng; weighted MLP dùng sample_weight thật ở sklearn 1.8. **Giới hạn:** nhạy khởi tạo, scale, số ca dương; không cần GPU. **Kết quả thật:** xem Precision cùng Recall, tránh bỏ qua cảnh báo sai khi Recall cao.

### Mất cân bằng và rò rỉ

**SMOTE** nội suy các điểm thiểu số; không tạo báo cáo tài chính thật. Chỉ chạy trên training sau preprocessing fit bằng training. Điểm tổng hợp có thể không giữ quan hệ kế toán. **Class/Sample Weights** tăng đóng góp lớp hiếm vào loss; không hoàn toàn tương đương giữa thuật toán.

**Data Leakage** xảy ra khi tương lai/test ảnh hưởng quá trình học. FinSight chia theo thời gian, kiểm tra công ty không trùng. Nửa validation dùng calibration; nửa còn lại chọn cấu hình và ngưỡng F1. Test đánh giá pipeline đã đóng băng. Không dịch nhãn nguồn thêm lần nữa hoặc dùng trạng thái lặp của công ty làm nhãn năm. Thiếu ngày công bố nên chưa phải point-in-time backtest nghiêm ngặt.

### Đọc kết quả và hiệu chuẩn

**Precision:** trong cảnh báo dương, bao nhiêu đúng. **Recall:** phát hiện được bao nhiêu ca dương. **F1:** trung bình điều hòa hai chỉ số. **Accuracy:** dễ cao khi đa số không phá sản. **ROC-AUC:** khả năng xếp hạng hai lớp. **Average Precision:** tổng hợp Precision–Recall, dùng chọn cấu hình. **Confusion matrix:** TN, FP, FN, TP cho thấy lỗi thực tế. **Brier Score và Reliability diagram:** đánh giá điểm xác suất trên cohort nguồn, cần đối chiếu tỷ lệ nền.

**Probability calibration** điều chỉnh điểm theo validation nguồn. Validation rất nhỏ (S5 chỉ có 8 ca dương trước khi chia đôi), nên điểm chưa phải xác suất phá sản đã xác thực cho Việt Nam. Đồng thuận mô hình cũng không phải xác suất. Giải thích độ nhạy thay một đầu vào bằng trung vị training không phải nhân quả, không cộng dồn thành tổng điểm. RF global importance và LR logit được tách khỏi giải thích cục bộ. Kết quả thực nghiệm từng thuật toán luôn lấy từ artifact thật trong tab Kết quả mô hình.
