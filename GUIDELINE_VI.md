# FinSight — Hướng dẫn sử dụng, cấu trúc và huấn luyện mô hình

Cập nhật ngày 08/12/2026. Tài liệu dành cho người dùng đồ án và thành viên tiếp tục phát triển dự án. Các lệnh dưới đây chạy từ thư mục gốc `C:\Project\FinSight` trên Windows PowerShell.

Đọc nhanh: [chạy ứng dụng](#2-chạy-ứng-dụng) → [thử VNM](#3-thử-vnm-từng-bước) → [cấu trúc thư mục](#5-cấu-trúc-thư-mục) → [huấn luyện](#8-huấn-luyện-mô-hình) → [kiểm tra kết quả](#10-kiểm-tra-và-tái-lập).

## 1. Project giải quyết bài toán gì?

FinSight là ứng dụng Streamlit chạy cục bộ, giao diện tiếng Việt, dùng báo cáo tài chính để **phân loại tín hiệu rủi ro phá sản trong năm kế tiếp của năm dữ liệu**. Báo cáo và biểu đồ giúp người dùng xem căn cứ sau khi đọc dự đoán.

Ví dụ: có dữ liệu năm đến **2025**, hệ thống tạo đặc trưng và phân loại cho **2026**. “Năm kế tiếp” phụ thuộc năm tham chiếu được chọn, không tự động là năm sau ngày hiện tại. Muốn dự đoán 2027 phải có dữ liệu năm 2026 đủ điều kiện; vài quý của 2026 chưa thay thế được báo cáo năm 2026.

Đầu vào là Bảng cân đối kế toán và Kết quả hoạt động kinh doanh. Đầu ra chính gồm công ty, khoảng năm đầu vào, năm dự đoán, mô hình, điểm mô hình, ngưỡng phân loại và thông báo có/chưa phát hiện tín hiệu. Dự án hiện thực hiện nhánh **dự báo phá sản** của đề tài; chưa tạo xếp hạng tín dụng AAA/BBB hoặc điểm tín dụng được kiểm định.

Ứng dụng đã có mô hình được huấn luyện thật và chạy dự đoán thật. Tuy nhiên, bộ huấn luyện có nhãn đang là dữ liệu nghiên cứu của Mỹ, các năm tài chính 1999–2018. **Điểm trả về cho VNM chưa được kiểm định thành xác suất phá sản tại Việt Nam.** Nhãn 0 chỉ nghĩa là điểm thấp hơn ngưỡng đã chọn, không bảo đảm doanh nghiệp an toàn. Dữ liệu Việt Nam gần đây phục vụ phân tích/đầu vào dự đoán, chưa bổ sung được nhãn phá sản cho tập huấn luyện.

## 2. Chạy ứng dụng

### Máy hiện tại đã được chuẩn bị

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

Mở <http://127.0.0.1:8501>. Nếu server đã chạy thì chỉ cần mở địa chỉ này. Nhấn `Ctrl+C` trong terminal sở hữu server để dừng. Không cần kích hoạt venv khi gọi trực tiếp Python như trên.

Ba mục trên thanh điều hướng:

| Mục | Khi nào dùng? |
|---|---|
| **Dự báo phá sản** | Tải báo cáo, kiểm tra đủ dữ liệu, xem kết quả, đổi mô hình và so sánh |
| **Cơ sở tài chính** | Xem số liệu nguồn, sáu tỷ số, biểu đồ và căn cứ của kết quả |
| **Nghiên cứu mô hình** | Xem thí nghiệm, đánh giá, đường ROC/PR, hiệu chỉnh và ví dụ lịch sử |

### Cài trên máy Windows mới

Môi trường đã thực chạy là Windows, CPython **3.14.6**. Dự án khai báo Python 3.11+, nhưng chưa kiểm tra độc lập Linux hoặc các phiên bản 3.11–3.13. Máy cần kết nối mạng để cài thư viện và tải dữ liệu công khai lần đầu; không cần GPU, cơ sở dữ liệu hay API trả phí.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe scripts/download_data.py
.\.venv\Scripts\python.exe scripts/prepare_data.py
.\.venv\Scripts\python.exe scripts/train_models.py
.\.venv\Scripts\python.exe scripts/evaluate_models.py
.\.venv\Scripts\python.exe scripts/backtest.py
.\.venv\Scripts\python.exe scripts/report_results.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

`py -3.14` cần một Python 3.14 đã cài; có thể dùng `python3.14` hoặc đường dẫn Python hợp lệ để tạo venv. Python toàn cục trên máy phát triển ban đầu trỏ nhầm môi trường hỏng, nên các lệnh còn lại luôn dùng `.venv\Scripts\python.exe`.

Có thể dùng `scripts/setup.ps1 -PythonCommand python3.14` để thực hiện chuỗi thiết lập có sẵn. Chi tiết hệ điều hành và yêu cầu mạng: [docs/setup.md](docs/setup.md). Máy mới không tự có file XLS riêng của chủ dự án; cần bản được phép sử dụng. Nguồn công khai và mẫu PNJ công khai được tái tạo qua script.

## 3. Thử VNM từng bước

1. Vào **Dự báo phá sản**, tải `VNM_BCTC_Tom_Tat.xls` tại thư mục gốc.
2. Chọn **Đọc báo cáo và dự báo**. Ứng dụng nhận bốn kỳ **Q4-2025, Q1-2026, Q2-2026, Q3-2026**. Đây là HTML có đuôi XLS; trình nhập hỗ trợ bố cục này.
3. Trạng thái ban đầu sẽ yêu cầu dữ liệu năm. File có các tỷ số lịch sử được tính sẵn, nhưng chúng không cung cấp đủ số liệu báo cáo năm để tính sáu đặc trưng theo công thức thống nhất.
4. Chọn **Bổ sung báo cáo năm VNM và dự báo**. Hệ thống lấy dữ liệu VNM **2020–2025** từ nguồn công khai đã tải trong máy. Đây là nguồn bổ sung riêng; bốn quý gốc và metadata của chúng vẫn được giữ. Thao tác không tải file riêng của bạn lên dịch vụ ngoài.
5. Hệ thống có sáu năm số dư, tính đủ tỷ số cho **2021–2025**, chọn lịch sử dài nhất đủ điều kiện là **S5**, sau đó chạy mô hình cho **2026**.
6. Đọc kết luận trước, rồi mở căn cứ sáu tỷ số, nguồn và các yếu tố nhạy cảm. Có thể mở phần **Đổi mô hình, lịch sử đầu vào hoặc năm tham chiếu**, chọn SVM hoặc mô hình khác mà không cần tải lại file.
7. Dùng chức năng so sánh để đặt các mô hình cạnh nhau. Xem **Cơ sở tài chính** khi cần tra số liệu; lựa chọn dữ liệu năm và quý được tách riêng để tránh trộn số tiền chưa rõ đơn vị với nguồn VND đã biết.

Kết quả thực tế được kiểm tra lại ngày 08/12/2026:

| Thuộc tính | Giá trị |
|---|---|
| Công ty | VNM |
| Đặc trưng | 30 giá trị: 6 tỷ số × 5 năm 2021–2025 |
| Số dư mở đầu phục vụ bình quân | Năm 2020 |
| Năm dự đoán | 2026 |
| Mô hình mặc định ở bộ artifact hiện tại | `s5_random_forest` |
| Điểm / ngưỡng | `0.0001605433` / `0.4683245089` |
| Kết luận | Nhãn 0 — Chưa phát hiện tín hiệu rủi ro phá sản |
| Khi chuyển sang SVM | Điểm `0.0020359539`, ngưỡng `0.1125639133`, nhãn 0 |

Các con số trên là kết quả của artifact/dữ liệu hiện tại, không được gán cố định trong ứng dụng. Điểm và ngưỡng thuộc cùng mô hình; không dùng ngưỡng của Random Forest để đọc điểm SVM. Mặc định được xếp theo Average Precision trên validation trong chiến lược đủ điều kiện, không dùng kết quả test để chọn.

**VNM đã hoạt động ở mức phần mềm và phép tính.** Chưa có nhãn kết cục pháp lý độc lập để khẳng định dự đoán VNM 2026 đúng hay để tính độ chính xác riêng cho VNM. Ngày công bố báo cáo năm chưa được kiểm chứng, nên ví dụ này cũng chưa chứng minh khả năng dự báo đúng thời điểm báo cáo thực sự được công bố.

Một chênh lệch nguồn đã được phát hiện: file XLS ghi ROEA 2025 là **30,67%**, còn tính từ báo cáo năm công khai theo công thức của dự án là **26,6457%**. Chưa xác minh được khác biệt do định nghĩa, phiên bản số liệu hay nguyên nhân khác. App không lấy tỷ số tính sẵn này làm đặc trưng. Xem [biên bản kiểm tra VNM](docs/vnm-verification-vi.md), [CSV tỷ số đã đối chiếu](experiments/vnm-audit/annual-ratios-verified.csv) và [ảnh kết quả thật](experiments/ui-prediction-first/03-vnm-bankruptcy-prediction.png).

## 4. Dữ liệu đi qua hệ thống như thế nào?

```mermaid
flowchart LR
    A[Báo cáo người dùng / nguồn công khai] --> B[Đọc file và chuẩn hóa]
    B --> C[Kiểm tra công ty, năm, đơn vị, số dư]
    C --> D[Tính sáu tỷ số]
    D --> E[Kiểm tra lịch sử S1 / S3 / S5]
    E --> F[Pipeline đã huấn luyện và calibrator]
    F --> G[Điểm, ngưỡng, phân loại năm t+1]
    D --> H[Căn cứ tài chính và biểu đồ]
    G --> H
```

`importers.py` đọc CSV, XLS thật, XLSX và một số bố cục HTML-XLS đã biết. `financial.py` chuẩn hóa, kiểm tra và tính tỷ số. `features.py` ghép lịch sử thành hàng đặc trưng đúng thứ tự. `workflow.py` kiểm tra dữ liệu đủ điều kiện và quản lý nguồn năm bổ sung. `prediction.py` kiểm tra artifact, chạy pipeline và giải thích kết quả. `app/` trình bày các bước này lên Streamlit.

Huấn luyện là quy trình riêng qua `scripts/train_models.py`. Upload trên UI **không huấn luyện lại** và không tự thêm doanh nghiệp vào tập train. Ứng dụng dùng các pipeline đã lưu trong `models/`. File upload được xử lý trong bộ nhớ phiên; ví dụ kiểm thử Playwright có lưu bản kết quả và ảnh cục bộ vào `experiments/`.

Biểu đồ có thể hiển thị nội suy/ước lượng lịch sử và dự phóng tuyến tính một năm. Các giá trị đó phục vụ quan sát; **không được dùng thay báo cáo thực tế để tạo đầu vào phân loại phá sản**. Dự phóng một tỷ số và dự báo phá sản là hai tác vụ khác nhau.

## 5. Cấu trúc thư mục

```text
FinSight/
├── AGENTS.md                    Quy tắc cho người/agent tiếp tục dự án
├── README.md                    Điểm bắt đầu và tình trạng tổng quát
├── GUIDELINE_VI.md               Hướng dẫn này
├── pyproject.toml               Cấu hình package, khoảng phiên bản phụ thuộc
├── requirements.lock.txt        Phiên bản môi trường lõi đã dùng
├── requirements-ui.txt          Playwright cho kiểm thử trình duyệt tùy chọn
├── app/
│   ├── main.py                  Điểm vào Streamlit
│   ├── prediction_view.py       Luồng dự báo chính
│   ├── supporting_views.py      Cơ sở tài chính và nghiên cứu mô hình
│   └── assets/logo.svg          Nhận diện giao diện
├── src/finsight/                Logic dùng chung; không phụ thuộc thao tác UI
├── scripts/                     Lệnh tái lập dữ liệu, train, đánh giá, kiểm thử
├── data/
│   ├── raw/                     Nguồn đã tải, giữ nguyên bản
│   ├── metadata/                Provenance, SHA256, profile, lý do loại mẫu
│   ├── processed/               Bảng chuẩn hóa, tỷ số, nhãn và cửa sổ S1/S3/S5
│   └── samples/                 Mẫu từ nguồn công khai, có nguồn gốc riêng
├── models/                      12 joblib pipeline và registry.json
├── experiments/                 Cấu hình, metrics, dự đoán, backtest, bằng chứng QA
├── tests/                       Kiểm thử tự động và kiểm tra dữ liệu thật
├── docs/                        Công thức, schema, thiết kế, quyết định, báo cáo
├── specs/                       F001–F016: hợp đồng và tiêu chí từng tính năng
├── tasks/                       Tiến độ, lệnh đã chạy, việc cần tiếp tục
├── configs/                     Cấu hình slogan hiện tại
└── references/ui/               Ảnh giao diện tham khảo
```

Các module quan trọng trong `src/finsight/`:

| File | Vai trò |
|---|---|
| `contracts.py` | Tên trường, thứ tự tỷ số/đặc trưng, phiên bản schema và nhãn hiển thị |
| `importers.py` | Nhận diện định dạng, ánh xạ trường, đọc báo cáo người dùng |
| `datasets.py` | Adapter các nguồn công khai, liên kết nhãn, checksum/provenance |
| `financial.py` | Chuẩn hóa đơn vị, kiểm tra chất lượng và công thức tài chính |
| `features.py` | Tạo cửa sổ lịch sử đúng công ty, đúng năm, đúng thứ tự |
| `workflow.py` | Lập kế hoạch dự đoán, bổ sung dữ liệu năm có chủ đích |
| `modeling.py` | Pipeline tiền xử lý, mô hình, SMOTE và tính điểm hiệu chỉnh |
| `evaluation.py` | Metrics, chọn ngưỡng từ validation và dữ liệu đường cong |
| `prediction.py` | Đọc registry, xác minh artifact, suy luận và giải thích |
| `trends.py` | Nội suy, ước lượng và dự phóng tỷ số để hiển thị |
| `templates.py` | Tạo mẫu nhập liệu trống |

`raw/`, các bảng lớn, model nhị phân và file riêng không phải tất cả đều được theo dõi bằng Git. Máy mới cần tái tạo chúng; không nên hiểu rằng sao chép riêng mã nguồn là đã có dữ liệu và model. Dự án đã được commit và push lên [hnmkhoa/FinSight](https://github.com/hnmkhoa/FinSight) theo yêu cầu ngày 08/12/2026, ở chế độ public giống repo `fashion-classifier`. Branch mặc định là `main`, đồng thời có `feat/finsight-initial-implementation`; chưa triển khai ứng dụng từ xa. Xem [danh sách file đã đưa vào commit](docs/commit-preparation-vi.md). Ảnh tham khảo của chủ dự án, ảnh/log UI và audit chi tiết chứa số liệu riêng vẫn ở máy; bản tổng hợp được giữ để tra bằng chứng.

## 6. Dữ liệu và sáu tỷ số

### Hai nhóm dữ liệu có vai trò khác nhau

| Nhóm | Dùng vào việc gì? | Giới hạn |
|---|---|---|
| Nguồn nghiên cứu Mỹ: 78.682 dòng, 8.971 công ty ẩn danh, năm 1999–2018 | Huấn luyện và đánh giá có nhãn | Khác thị trường Việt Nam và chưa đáp ứng dữ liệu có nhãn của 5 năm gần nhất |
| Báo cáo Việt Nam công khai, gồm VNM/PNJ 2020–2025 | Đầu vào phân tích/dự đoán; cung cấp số dư mở đầu | Chưa có nhãn phá sản tương thích để huấn luyện |
| File VNM/POM do chủ dự án cung cấp | Thử trình nhập và phân tích báo cáo riêng | Giữ nguyên dữ liệu, khoảng trống và đơn vị chưa xác nhận |

Nguồn Mỹ là bản snapshot 2022; nhãn theo năm được liên kết từ archive nghiên cứu riêng. Toàn bộ **6.190 anchor có nhãn** đã có liên kết duy nhất qua 18 trường trong ba năm. Trường `failed` lặp theo công ty ở CSV gốc không phải nhãn phá sản cho từng năm. Nhãn archive đã mang ý nghĩa kết cục năm kế tiếp; không dịch thêm một năm nữa. Xem [quyết định dữ liệu](docs/decisions/ADR-0001-dataset-selection.md).

Nguồn Việt Nam là `thanhnp-uel/vietnam-listed-companies-financial-statements`, bản v1.0.0, được ghim revision khi tải. Nguồn/URL, revision, ngày tải, giấy phép và checksum xem tại [provenance.json](data/metadata/provenance.json) và [dataset-mapping.md](docs/dataset-mapping.md). Dữ liệu này là nguồn tổng hợp công khai, chưa phải đối chiếu độc lập toàn bộ PDF báo cáo kiểm toán gốc.

### Các trường đầu vào

Mỗi dòng chuẩn hóa mô tả một công ty và một kỳ. Metadata gồm `company_id`, năm, loại kỳ, kỳ cụ thể, tiền tệ, hệ số đơn vị và nguồn. Chín trường tài chính cốt lõi là tài sản ngắn hạn, nợ ngắn hạn, hàng tồn kho, tổng tài sản, tổng nợ phải trả, vốn chủ, doanh thu, giá vốn và lợi nhuận sau thuế toàn doanh nghiệp. Chi tiết tên cột: [financial-schema.md](docs/financial-schema.md).

Nếu nhập `100` với đơn vị triệu VND, số chuẩn hóa là `100 × 1.000.000` VND. Không tự suy tiền tệ/hệ số từ độ lớn con số hoặc đơn vị EPS. File VNM gốc chưa khai báo rõ đơn vị tiền; app giữ trạng thái chưa xác nhận. Nguồn năm bổ sung có metadata VND riêng.

### Công thức thống nhất

| Tỷ số | Công thức | Đơn vị |
|---|---|---|
| Current Ratio | Tài sản ngắn hạn / Nợ ngắn hạn | Lần |
| Quick Ratio | (Tài sản ngắn hạn − Hàng tồn kho) / Nợ ngắn hạn | Lần; công thức giản lược |
| Inventory Turnover | Giá vốn năm / Bình quân tồn kho đầu và cuối năm | Vòng/năm |
| ROE | LNST / Bình quân vốn chủ đầu và cuối năm | Lưu dạng tỷ lệ, UI hiển thị % |
| ROA | LNST / Bình quân tổng tài sản đầu và cuối năm | Lưu dạng tỷ lệ, UI hiển thị % |
| Debt-to-Equity | Tổng nợ phải trả / Vốn chủ cuối năm | Lần; bao gồm toàn bộ nợ phải trả |

Bình quân là `(số dư năm t−1 + số dư năm t) / 2`. Ví dụ ROE lưu `0,266457...` sẽ hiển thị `26,6457...%`; không nhân 100 trước khi đưa vào mô hình.

Phải có năm mở đầu liền trước, cùng công ty, tiền tệ tương thích và dữ liệu thực tế. Thiếu năm, mẫu số bằng 0, vốn đổi dấu hoặc dữ liệu không hợp lệ sẽ sinh tỷ số thiếu kèm ghi chú; không tự điền 0. Vốn âm giữ cảnh báo và được xử lý theo từng công thức; không tự gán nhãn phá sản. Bộ lọc mô hình yêu cầu đầy đủ sáu tỷ số thực tế. Công thức và ngoại lệ đầy đủ: [financial-formulas.md](docs/financial-formulas.md).

## 7. S1, S3, S5 và ý nghĩa đầu ra

| Chiến lược | Năm tỷ số khi t = 2025 | Số đặc trưng | Số năm báo cáo tối thiểu để có số dư bình quân |
|---|---|---:|---|
| S1 | 2025 | 6 | 2024–2025: 2 năm |
| S3 | 2023–2025 | 18 | 2022–2025: 4 năm |
| S5 | 2021–2025 | 30 | 2020–2025: 6 năm |

Mỗi năm có cùng thứ tự: Current Ratio, Quick Ratio, Inventory Turnover, ROE, ROA, Debt-to-Equity. Ghép năm cũ trước, năm mới sau. Với S5, tên như `roe_t_minus_4` là ROE 2021, `roe_t_minus_0` là ROE 2025. Không đảo thứ tự dù tổng số cột giống nhau.

Điểm sau hiệu chỉnh được so với ngưỡng riêng của model: `score >= threshold` cho nhãn 1, còn lại nhãn 0. Ngưỡng lấy từ validation. Điểm trong khoảng 0–1 không tự chứng minh là xác suất đáng tin cho mọi thị trường.

Giải thích mặc định thay lần lượt một đặc trưng bằng trung vị train rồi đo thay đổi điểm. Đây là độ nhạy cục bộ, không chứng minh quan hệ nhân quả; các mức đóng góp không cộng thành tổng điểm. Hệ số logit của Logistic Regression và tầm quan trọng toàn cục của Random Forest được phân biệt riêng.

## 8. Huấn luyện mô hình

### Bước 1 — Tải và chuẩn bị dữ liệu

```powershell
.\.venv\Scripts\python.exe scripts/download_data.py
.\.venv\Scripts\python.exe scripts/prepare_data.py
```

Script tải giữ nguyên raw, kiểm tra nguồn/hash và ghi metadata. Script chuẩn bị ánh xạ tài khoản, tính tỷ số, ghép nhãn và tạo `windows_s1.parquet`, `windows_s3.parquet`, `windows_s5.parquet`. Mẫu bị loại có lý do trong `data/metadata/rejected_s*.json`; thống kê thật ở `dataset_profile.json`.

Đang có **4.319 mẫu S1 / 3.638 mẫu S3 / 2.871 mẫu S5** đủ điều kiện. Lịch sử dài hơn đòi hỏi dữ liệu đầy đủ hơn nên số mẫu giảm. Bộ train, validation và test theo anchor năm của archive: train kết thúc 2014, validation 2015, test 2016–2018; công ty giữa ba tập không trùng nhau. Lịch sử cũ của một mẫu chỉ chứa dữ liệu quá khứ. Không chia ngẫu nhiên mọi dòng công ty-năm vào ba tập.

### Bước 2 — Chạy ma trận 36 cấu hình

```powershell
.\.venv\Scripts\python.exe scripts/train_models.py
```

Nếu registry đã có đủ 12 artifact tương thích, lệnh kiểm tra rồi bỏ qua train. Đây là hành vi mong muốn trên checkout đã chuẩn bị, không phải lỗi lệnh không hoạt động.

Ma trận gồm **4 thuật toán × 3 chiến lược × 3 cách xử lý mất cân bằng = 36 cấu hình**, seed 42. Đây là thí nghiệm có giới hạn với tham số cố định, chưa phải tìm kiếm siêu tham số diện rộng.

| Thuật toán | Cấu hình chính trong mã hiện tại |
|---|---|
| Logistic Regression | `C=1`, `max_iter=1000` |
| SVM | RBF, `C=1`, `gamma=scale`, `probability=False` |
| Random Forest | 100 cây, `max_depth=8`, `min_samples_leaf=5`, 2 worker |
| MLP Neural Network | Hai lớp 32/16, ReLU, Adam, `alpha=0.01`, learning rate 0.001, tối đa 200 epoch |

MLP dùng early stopping với 15% **bên trong train**, patience 15. Các thư viện và tham số thực xem [modeling.py](src/finsight/modeling.py), [train_models.py](scripts/train_models.py), manifest và `experiments/configurations.json`.

Ba cách xử lý mất cân bằng:

| Cách | Thực hiện |
|---|---|
| `original` | Giữ phân bố train gốc |
| `smote` | SMOTE trên train, tỷ lệ minority/majority mục tiêu 0,5; tối đa 5 hàng xóm |
| `weighted` | LR/SVM/RF dùng `class_weight=balanced`; MLP dùng `sample_weight` thật |

SMOTE tạo điểm trong không gian đặc trưng, không tạo báo cáo tài chính thực. Những điểm này có thể chưa bảo đảm quan hệ kế toán; không mô tả chúng là doanh nghiệp có thật.

### Bước 3 — Tiền xử lý và ngăn rò rỉ dữ liệu

Pipeline là **median imputer → chặn ngoại lệ tại phân vị 0,5%/99,5% → StandardScaler → SMOTE nếu chọn → classifier**. Các bước có trạng thái chỉ fit bằng train. Validation và test chỉ transform/predict, không fit lại hay SMOTE.

Cửa sổ đủ điều kiện đã phải đầy đủ các tỷ số; imputer vẫn được lưu phòng thủ trong pipeline, không phải cách lách điều kiện thiếu năm/báo cáo. Đầu vào được nội suy hoặc dự phóng vẫn bị từ chối.

### Bước 4 — Chọn cấu hình, hiệu chỉnh và ngưỡng

Validation được chia đôi phân tầng với seed cố định. Một nửa dành riêng để fit sigmoid calibrator; nửa còn lại chọn phương pháp mất cân bằng tốt nhất theo **Average Precision từ điểm thô**, trong từng cặp thuật toán/chiến lược. Pipeline được chọn giữ nguyên. Calibrator học trên nửa dự trữ; ngưỡng tối đa F1 lấy ở nửa selection sau hiệu chỉnh.

Cuối cùng có **12 model được chọn**: 4 thuật toán × 3 chiến lược. Test chỉ đánh giá bằng pipeline, calibrator và ngưỡng đã khóa; không lấy test để chỉnh ngưỡng hay chọn cách SMOTE/weighted. Đánh giá lại dự đoán test đã lưu để kiểm tra tái lập không phải lượt thử nghiệm mới.

Validation rất nhỏ: S1/S3/S5 chỉ có **13/10/8 mẫu dương trước khi chia đôi**, S5 chỉ còn bốn mẫu dương cho calibration. Hiệu chỉnh và việc chọn mô hình có thể thiếu ổn định; chưa có nghiên cứu nhiều seed hay khoảng tin cậy để khẳng định độ bền.

### Bước 5 — Đọc kết quả và kiểm tra artifact

```powershell
.\.venv\Scripts\python.exe scripts/evaluate_models.py
.\.venv\Scripts\python.exe scripts/backtest.py
.\.venv\Scripts\python.exe scripts/report_results.py
```

| Nơi lưu | Nội dung |
|---|---|
| `experiments/configurations.json` | 36 cấu hình, trạng thái, validation, thời gian, warning |
| `models/registry.json` | 12 model được chọn, thứ tự feature, phương pháp, ngưỡng, metrics, hash, phiên bản |
| `models/*.joblib` | Pipeline đã fit, calibrator, trung vị train phục vụ giải thích |
| `experiments/predictions/` | Dự đoán test của các model |
| `experiments/matched_cohort.json` | So sánh trên cùng 1.557 cặp công ty/năm đủ S5 |
| `experiments/backtesting.json` | 20 ví dụ ẩn danh có nhãn từ cohort test hiện hữu |
| `docs/experiment-results.md` | Báo cáo kết quả thí nghiệm đã chạy |

Metrics gồm Precision, Recall, F1 lớp phá sản, ROC-AUC, Average Precision, confusion matrix, Brier, baseline dự đoán lớp đa số và đường cong. Dữ liệu mất cân bằng có thể cho Accuracy cao dù bỏ sót phần lớn ca phá sản; phải đọc Recall/Precision/AP cùng baseline. So sánh S1/S3/S5 trên tập khác nhau chưa đủ chứng minh lịch sử dài tốt hơn; dùng thêm bảng cùng cohort.

20 ví dụ lịch sử là 10 mẫu dương và 10 mẫu âm chọn theo ID ẩn danh, không chọn theo dự đoán đúng. Chúng minh họa test đã có, không phải 20 doanh nghiệp Việt Nam được kiểm định bên ngoài.

### Khi chủ động muốn huấn luyện lại

```powershell
.\.venv\Scripts\python.exe scripts/train_models.py --force
.\.venv\Scripts\python.exe scripts/evaluate_models.py
.\.venv\Scripts\python.exe scripts/backtest.py
.\.venv\Scripts\python.exe scripts/report_results.py
```

`--force` **ghi thay artifact, registry và kết quả thí nghiệm tại các đường dẫn hiện tại**. Nếu cần so sánh với lần cũ, lưu bản sao dữ liệu/model/kết quả và ghi lại provenance/phiên bản trước khi chạy. Đợt viết hướng dẫn này không chạy `--force`, không sửa model hay ngưỡng.

Không dùng thêm `--strategies` để thử một phần rồi coi registry mới là đủ 12 model: script tạo registry cho chính lượt chạy đó. Nếu đổi công thức hoặc feature, phải tăng phiên bản tương thích, tạo lại dữ liệu đặc trưng, huấn luyện và kiểm tra lại artifact. Nếu đổi sklearn/numpy/joblib/imbalanced-learn, cần kiểm tra hoặc tái tạo artifact tương thích; không sửa manifest để bỏ qua kiểm tra.

## 9. Thêm báo cáo hoặc phát triển tiếp

Với doanh nghiệp mới, dùng mẫu trống trong phần nhập nâng cao hoặc ánh xạ tên cột. Kiểm tra công ty, loại kỳ, tiền tệ, hệ số đơn vị và năm trước khi dự đoán. Nhiều file chỉ ghép khi dữ liệu tương thích; bản ghi trùng mâu thuẫn phải được giải quyết, không âm thầm ghi đè.

Nếu bổ sung nguồn dữ liệu, đặt file gốc dưới `data/raw/`, ghi nguồn/ngày/revision/hash và giấy phép, rồi viết adapter có kiểm tra ánh xạ. Đừng sửa trực tiếp raw để làm số liệu hợp công thức. Nhãn phá sản phải có định nghĩa và thời gian chứng minh; hủy niêm yết, khó khăn tài chính hay vốn âm không tự đồng nghĩa phá sản.

Trước khi sửa hành vi, đọc `AGENTS.md`, [setup](docs/setup.md), [tình trạng](docs/project-status.md), [master prompt](docs/master-project-prompt.txt) và `specs/F*.md` liên quan. Sửa code cùng spec, chạy kiểm tra phù hợp và cập nhật task/handoff. Hợp đồng tài chính/đặc trưng đổi thì phải xét mọi artifact phụ thuộc, không chỉ màn hình.

## 10. Kiểm tra và tái lập

Kiểm tra phép tính VNM độc lập với hàm tính của app:

```powershell
.\.venv\Scripts\python.exe scripts/audit_vnm.py
```

Lệnh đọc lại HTML gốc và các item Parquet, tính sáu công thức bằng Decimal, đối chiếu số chuẩn hóa, 30 tỷ số, thứ tự vector và kết quả cả 12 pipeline. Kết quả lưu ở `experiments/vnm-audit/`. Nó cần file VNM riêng và nguồn/model đã chuẩn bị; không phải audit pháp lý hay đối chiếu toàn bộ PDF gốc.

Kiểm thử trình duyệt thật, khi ứng dụng đang chạy và máy đã có Google Chrome:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-ui.txt
.\.venv\Scripts\python.exe scripts/playwright_prediction.py
.\.venv\Scripts\python.exe scripts/audit_vnm.py --browser-exports
```

Playwright chạy headless, tải file thật qua input của trình duyệt, thực hiện chín bước, chụp ảnh và xuất hai JSON kết quả RF/SVM vào `experiments/ui-prediction-first/`. Cờ `--browser-exports` đối chiếu thêm 30 feature và kết quả của hai JSON với phép tính độc lập. Cần chạy browser trước để có bản xuất mới. Sau khi sửa module UI Python, khởi động lại Streamlit trước lượt QA cuối.

Kiểm tra tổng hợp:

```powershell
.\.venv\Scripts\python.exe scripts/verify_project.py --url http://127.0.0.1:8501
```

Lệnh này chạy compile, `pip check`, xác minh 12 artifact/metrics đã lưu, pytest và HTTP health. Nó đọc trạng thái browser đã lưu và so hash mã UI; **không tự chạy Playwright**. Nếu chưa chạy server, bỏ `--url`. Kết quả: `experiments/verification.json`, `experiments/pytest-results.xml`.

Đợt kiểm tra 08/12/2026 đã có **47 tests pass**, **291 đối chiếu trong audit VNM pass** khi kèm hai browser export, và chín bước Chrome pass, không lỗi page/console. Audit mang trạng thái `PASSED_WITH_SOURCE_LIMITATIONS` do chênh lệch tỷ số tính sẵn giữa hai nguồn. Trên máy không có file riêng/dữ liệu/model, các integration test tương ứng có thể skip; không được gọi skip là đã kiểm tra file thật.

## 11. Các tình huống thường gặp

| Hiện tượng | Giải thích / cách xử lý |
|---|---|
| VNM upload xong chưa có kết quả | File đang là quý. Bổ sung báo cáo năm bằng nút có nguồn rõ ràng hoặc nhập báo cáo năm hợp lệ |
| Có 5 năm mà chưa chọn được S5 | Cần thêm năm số dư mở đầu để tính bình quân cho năm tỷ số đầu tiên |
| POM không đủ lịch sử hoặc thiếu ROE | File hiện tại thiếu 2023; vốn chủ đổi dấu năm 2025. Không điền số hoặc suy nhãn để ép dự đoán |
| ROE hiển thị khác bảng tỷ số bên ngoài | So định nghĩa LNST, vốn bình quân/cuối kỳ, hợp nhất/công ty mẹ và phiên bản nguồn; giữ chênh lệch cho đến khi đối chiếu được |
| Mô hình không tải vì hash/version | Dùng dependency lock và artifact đáng tin tương thích; tái tạo có chủ đích nếu cần |
| Train không chạy lại | Registry đủ 12 artifact đã được kiểm tra, script chủ động bỏ qua; `--force` chỉ cho lần thay thế có chủ đích |
| Chọn model nhưng giao diện vẫn cũ sau sửa code | Khởi động lại server sở hữu tiến trình rồi chạy lại browser QA |
| Playwright thiếu Chrome | Cài Chrome và thư viện UI tùy chọn; core app không cần Playwright để chạy |
| Không tìm thấy file PNJ gốc | File XLS của chủ dự án chưa được cung cấp. CSV PNJ công khai là nguồn khác, không được gọi là file gốc ấy |

Chỉ tải model joblib được tạo từ checkout đáng tin của mình. Hash giúp phát hiện thay đổi file, không chứng minh một pickle từ bên ngoài an toàn. Không thêm chức năng nhận model nhị phân không đáng tin qua upload.

## 12. Trình bày đồ án và phần còn phải hoàn thiện

Có thể demo theo thứ tự: nêu bài toán dự đoán t+1 → upload VNM → giải thích vì sao quý chưa đủ → bổ sung nguồn năm rõ ràng → xem dự đoán 2026 → đối chiếu sáu tỷ số → chuyển SVM/so sánh → mở nghiên cứu để trình bày SMOTE/class weights, chia tập và metrics.

Các thành phần kỹ thuật đã có là nhập/chuẩn hóa báo cáo, sáu nhóm tỷ số yêu cầu, SVM/MLP/ensemble, ba cách xử lý mất cân bằng, các cửa sổ lịch sử và đánh giá thực nghiệm có lưu bằng chứng. Tuy nhiên, yêu cầu dữ liệu có nhãn cho ít nhất năm năm gần đây **chưa được đáp ứng bởi bộ train hiện tại**. Có dữ liệu đầu vào VNM 2021–2025 không tự giải quyết thiếu nhãn huấn luyện gần đây.

Để nâng thành kết luận đáng tin cho Việt Nam cần thu thập nhãn phá sản xác thực, kiểm tra ngày sự kiện/ngày công bố báo cáo, xây tập kiểm định Việt Nam riêng và đánh giá lại độ ổn định/hiệu chỉnh. Hiện chưa kiểm tra mobile, hộp thoại upload native, máy sạch độc lập hoặc Linux. Xem [requirement-traceability.md](docs/requirement-traceability.md), [limitations.md](docs/limitations.md), [project-status.md](docs/project-status.md) và [T003](tasks/T003-vnm-audit-and-vietnamese-guide.md) để tiếp tục đúng phạm vi.
