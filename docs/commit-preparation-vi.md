# Chuẩn bị commit đầu tiên của FinSight

Cập nhật xuất bản: prompt đầu README đã đổi sang tiếng Anh; initial commit `0afe724` đã push lên [hnmkhoa/FinSight](https://github.com/hnmkhoa/FinSight), gồm `main` và `feat/finsight-initial-implementation`. Repo public giống `fashion-classifier`, default branch `main`, theo yêu cầu chủ dự án. Các trạng thái “chưa commit/push” bên dưới ghi lại mốc chuẩn bị trước khi xuất bản; kết quả được lưu trong T004 và project-status.

Ngày 08/12/2026. Branch: `feat/finsight-initial-implementation`. Repository được khởi tạo từ workspace chưa có Git; đang chuẩn bị **initial commit**, chưa có commit trước đó để so diff. Chưa cấu hình remote, chưa commit/push/merge.

Đã stage **118 file**, tổng khoảng **4,7 MB** nội dung Git. Regression cuối: **47 tests pass**, không fail/error/skip, 8,09 giây; một cảnh báo xlrd đã có từ trước. Lỗi quyền thư mục tạm ở lượt đầu đã được xử lý bằng thư mục tạm mới trong `experiments/local-qa/` được ignore.

## Các nhóm đưa vào commit

| Nhóm | Các file/thư mục | Lý do |
|---|---|---|
| Mã ứng dụng | `app/`, `src/finsight/`, `configs/`, `.streamlit/config.toml` | Giao diện dự báo, nghiệp vụ tài chính, pipeline và cấu hình hiển thị |
| Tái lập môi trường | `pyproject.toml`, `requirements.txt`, `requirements.lock.txt`, `requirements-ui.txt`, `scripts/` | Cài đặt, tải/chuẩn bị dữ liệu, huấn luyện, đánh giá, chạy và kiểm thử |
| Kiểm thử | `tests/` | Kiểm tra công thức, import, mô hình, workflow và VNM thật khi có nguồn cần thiết |
| Hướng dẫn và đặc tả | `README.md`, `GUIDELINE_VI.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/`, `specs/`, `tasks/` | Giữ yêu cầu, hợp đồng, quyết định, kết quả thật và hướng dẫn tiếp tục |
| Metadata | `data/metadata/` | Nguồn/revision/hash, thống kê, lý do loại mẫu và dấu vết file gốc; không chứa bản file XLS |
| Manifest model | `models/registry.json` | Cấu hình, thứ tự feature, ngưỡng, metrics và checksum model để tái lập |
| Bằng chứng gọn | Các JSON/XML tổng hợp ở `experiments/`, `ui-prediction-first/browser-results.json`, `vnm-audit/summary.json`, `vnm-audit/annual-ratios-verified.csv` | Kết quả thực nghiệm đã chạy, tình trạng browser và tỷ số từ nguồn năm công khai |
| Quy tắc Git | `.gitignore`, `.gitattributes` | Loại dữ liệu riêng/file sinh ra và thống nhất line ending |

`experiments/backtesting.json` chứa các ví dụ ẩn danh từ tập nghiên cứu công khai; không phải hồ sơ phá sản đã xác minh của doanh nghiệp Việt Nam. `owner_inputs.json` giữ tên/hash/nguồn gốc file để bảo toàn, không đính kèm nội dung file riêng.

## Các file giữ ở máy, không đưa vào commit

| File/thư mục | Cách xử lý |
|---|---|
| `VNM_BCTC_Tom_Tat.xls`, `POM_BCTC_Tom_Tat.xls` | File riêng do chủ dự án cung cấp, giữ nguyên |
| `references/ui/` | Ảnh tham khảo do chủ dự án cung cấp, chưa có quyền phát hành ra ngoài |
| `.venv/`, `__pycache__/`, `.pytest_cache/`, `*.egg-info/` | Tái tạo bằng môi trường/lệnh chuẩn |
| `data/raw/`, `data/processed/`, `data/samples/` | Nguồn/bảng sinh ra; lấy lại bằng script và provenance |
| `models/*.joblib` | Model nhị phân; tái tạo bằng quy trình huấn luyện và kiểm tra registry |
| `experiments/predictions/` | CSV dự đoán từng mẫu, có thể tạo lại |
| `experiments/ui-vnm/`, ảnh/TXT/export/probe trong `ui-prediction-first/` | File kiểm thử cục bộ; một số chứa số liệu từ XLS riêng |
| `experiments/vnm-audit/audit.json` | Audit đầy đủ có các ô số liệu riêng; giữ bản summary thay thế trong Git |
| `.env`, `.env.*`, `.streamlit/secrets.toml`, `*.log` | Bí mật và dữ liệu chạy cục bộ |

Không xóa hoặc chuyển chỗ các file trên. `.gitignore` chỉ giữ chúng ngoài Git. Mã nguồn và tài liệu vẫn có thể nhắc đường dẫn bằng chứng cục bộ; trên máy mới cần chạy lại quy trình hoặc có nguồn riêng được phép sử dụng. Model/raw không nằm trong commit nên clone mã nguồn chưa đủ để chạy suy luận ngay.

## Kiểm tra trước khi commit

- Danh sách staged phải chỉ có file đã rà; không dùng `git add -f` cho file riêng/ignored.
- Quét chữ ký khóa riêng, token/API key và credential trong URL: lượt rà đầu chưa phát hiện mẫu phù hợp. Đây là kiểm tra theo mẫu, không chứng nhận tuyệt đối không có bí mật.
- Kiểm tra whitespace bằng `git diff --cached --check` và xem kích thước/danh sách staged.
- Kết quả regression thực chạy và tình trạng staging được ghi ở [T004](../tasks/T004-git-preparation.md).
- Bộ dữ liệu có điều kiện giấy phép/ghi nguồn riêng; README/provenance giữ attribution. Chưa tự chọn giấy phép phát hành cho mã ứng dụng.

Các lệnh xem lại ở thư mục gốc:

```powershell
git status --short --branch
git diff --cached --stat
git diff --cached --name-only
git diff --cached --check
git diff --cached -- .gitignore .gitattributes
```

Commit message đề xuất:

```text
feat: initialize FinSight bankruptcy research application
```

Chưa chạy `git commit`. Sau khi xem staged diff, có thể tạo initial commit bằng message trên. Chưa đặt remote hoặc push tự động.

Lưu ý môi trường Windows: `.git` được tạo bởi tài khoản sandbox nên Git của tài khoản Windows báo khác owner. Đã đăng ký riêng `C:/Project/FinSight` trong `safe.directory` của tài khoản để dùng lệnh bình thường; không thay đổi danh tính `user.name`/`user.email`.

## Danh sách staged đầy đủ

- `.gitattributes`
- `.gitignore`
- `.streamlit/config.toml`
- `AGENTS.md`
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- `GUIDELINE_VI.md`
- `README.md`
- `app/assets/logo.svg`
- `app/main.py`
- `app/prediction_view.py`
- `app/supporting_views.py`
- `configs/slogans.json`
- `data/metadata/dataset_profile.json`
- `data/metadata/owner_inputs.json`
- `data/metadata/provenance.json`
- `data/metadata/rejected_s1.json`
- `data/metadata/rejected_s3.json`
- `data/metadata/rejected_s5.json`
- `docs/agent-prompts.md`
- `docs/architecture.md`
- `docs/backtesting-investigation.md`
- `docs/commit-preparation-vi.md`
- `docs/dataset-investigation.md`
- `docs/dataset-mapping.md`
- `docs/decisions/ADR-0001-dataset-selection.md`
- `docs/decisions/ADR-0002-financial-and-model-contracts.md`
- `docs/decisions/ADR-0003-prediction-first.md`
- `docs/delivery-report.md`
- `docs/development-workflow.md`
- `docs/experiment-results.md`
- `docs/financial-formulas.md`
- `docs/financial-schema.md`
- `docs/limitations.md`
- `docs/machine-learning.md`
- `docs/master-project-prompt.txt`
- `docs/model-knowledge-vi.md`
- `docs/project-status.md`
- `docs/requirement-traceability.md`
- `docs/requirements.md`
- `docs/setup.md`
- `docs/ui/prediction-first-guide.md`
- `docs/ui/prediction-first-verification.md`
- `docs/ui/reference-review.md`
- `docs/verification.md`
- `docs/vnm-verification-vi.md`
- `experiments/backtesting.json`
- `experiments/configurations.json`
- `experiments/evaluation_verification.json`
- `experiments/forecast_validation.json`
- `experiments/matched_cohort.json`
- `experiments/pytest-results.xml`
- `experiments/run_summary.json`
- `experiments/ui-prediction-first/browser-results.json`
- `experiments/verification.json`
- `experiments/vnm-audit/annual-ratios-verified.csv`
- `experiments/vnm-audit/summary.json`
- `models/registry.json`
- `pyproject.toml`
- `requirements-ui.txt`
- `requirements.lock.txt`
- `requirements.txt`
- `scripts/audit_vnm.py`
- `scripts/backtest.py`
- `scripts/download_data.py`
- `scripts/evaluate_models.py`
- `scripts/playwright_prediction.py`
- `scripts/playwright_vnm.py`
- `scripts/prepare_data.py`
- `scripts/report_results.py`
- `scripts/setup.ps1`
- `scripts/setup.sh`
- `scripts/start.ps1`
- `scripts/start.sh`
- `scripts/train_models.py`
- `scripts/verify_project.py`
- `specs/F001.md`
- `specs/F002.md`
- `specs/F003.md`
- `specs/F004.md`
- `specs/F005.md`
- `specs/F006.md`
- `specs/F007.md`
- `specs/F008.md`
- `specs/F009.md`
- `specs/F010.md`
- `specs/F011.md`
- `specs/F012.md`
- `specs/F013.md`
- `specs/F014.md`
- `specs/F015.md`
- `specs/F016.md`
- `specs/INDEX.md`
- `src/finsight/__init__.py`
- `src/finsight/contracts.py`
- `src/finsight/datasets.py`
- `src/finsight/evaluation.py`
- `src/finsight/features.py`
- `src/finsight/financial.py`
- `src/finsight/importers.py`
- `src/finsight/modeling.py`
- `src/finsight/prediction.py`
- `src/finsight/templates.py`
- `src/finsight/trends.py`
- `src/finsight/workflow.py`
- `tasks/T001-initial-implementation.md`
- `tasks/T002-prediction-first.md`
- `tasks/T003-vnm-audit-and-vietnamese-guide.md`
- `tasks/T004-git-preparation.md`
- `tests/conftest.py`
- `tests/test_app.py`
- `tests/test_features_trends.py`
- `tests/test_financial.py`
- `tests/test_import.py`
- `tests/test_models.py`
- `tests/test_owner_samples.py`
- `tests/test_vnm_audit.py`
- `tests/test_workflow.py`
