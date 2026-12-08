> **AI onboarding prompt — paste into an assistant with access to this repository:** "You are onboarding to FinSight, a local Vietnamese financial analysis and next-year bankruptcy research application. First read `AGENTS.md`, `GUIDELINE_VI.md`, `docs/master-project-prompt.txt`, `docs/project-status.md`, and `docs/setup.md`. Then review `docs/architecture.md`, `docs/financial-formulas.md`, `docs/financial-schema.md`, `docs/dataset-mapping.md`, `docs/machine-learning.md`, and the relevant `specs/F*.md`. Explain the project objectives, directory structure, financial-statement-to-feature-to-prediction workflow, training and evaluation protocol, verified results, and remaining research limitations. Inspect the actual Git state, environment, available data, and model artifacts. Use the project's `.venv` Python and documented setup commands to start the application and verify the core workflow, reusing trusted compatible artifacts. Preserve private inputs and raw data; never fabricate financial values, labels, metrics, or test results. Clearly distinguish completed verification from untested assumptions and report blockers and next steps. Do not change application behavior without a requested task."

# FinSight

Corporate Financial Analysis & Bankruptcy Risk Prediction · v1.0.0 research implementation.

Source repository: [hnmkhoa/FinSight](https://github.com/hnmkhoa/FinSight) · Default branch: `main`.

A local Vietnamese Streamlit app for importing financial statements, calculating six consistent ratios, exploring actual/estimated/forecast series, and comparing real fitted next-year bankruptcy classifiers. No paid API, database or GPU is required.

**Hướng dẫn tiếng Việt:** [Giới thiệu project, cấu trúc thư mục, cách sử dụng và huấn luyện mô hình](GUIDELINE_VI.md). [Biên bản kiểm tra số liệu VNM](docs/vnm-verification-vi.md) ghi rõ các phép tính đã khớp và chênh lệch giữa hai nguồn tỷ số.

**Verified locally:** 36 imbalance/model/strategy configurations, 12 selected pipelines, 20 anonymous historical test-company demonstrations, and 47 passing automated tests. Real Chrome/Playwright VNM upload-to-prediction verification passed with nine screenshots. An independent VNM audit passed 291 comparisons, with an unresolved cross-source precomputed-ratio warning; see docs/vnm-verification-vi.md. This is a working research application, not full academic compliance: latest-five-year labeled training coverage and validated Vietnamese bankruptcy outcomes remain missing.

## Start

On this prepared Windows checkout:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

Open <http://127.0.0.1:8501>. Start in the bankruptcy-prediction destination. Upload your statement and choose the read/predict action. Quarterly-only VNM offers an explicit action to add separately sourced public VNM annual 2020-2025 reports, then displays the real VNM result automatically. Ratios, charts and reports are supporting evidence after the result. See [the current user walkthrough](docs/ui/prediction-first-guide.md). Owner VNM/POM originals are preserved; original PNJ summary XLS remains absent. Four UI references were inspected.

New computer:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe scripts/download_data.py
.\.venv\Scripts\python.exe scripts/prepare_data.py
.\.venv\Scripts\python.exe scripts/train_models.py
.\.venv\Scripts\python.exe scripts/evaluate_models.py
.\.venv\Scripts\python.exe scripts/backtest.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

See [cross-platform setup](docs/setup.md), [current status](docs/project-status.md), [prediction-first guide](docs/ui/prediction-first-guide.md), [dataset investigation](docs/dataset-investigation.md), [actual experiment summary](docs/experiment-results.md) and [verification](docs/verification.md). `scripts/setup.ps1` and `scripts/setup.sh` automate setup without unnecessary retraining.

## What the app does

- Imports row-per-period CSV, genuine XLS/XLSX, and documented HTML tables with XLS extensions; supports compatible multi-file imports, explicit Vietnamese number formatting, year-column tables and simple field mapping.
- Detects company/period/currency/unit/missing values and rejects conflicting duplicates. Quarterly, YTD and TTM records stay separate from annual models.
- Calculates Current Ratio, simplified Quick Ratio, Inventory Turnover, ROE, ROA and total-liabilities-to-equity from one shared service. Average denominators need a compatible opening year; invalid values remain missing.
- Shows Plotly charts, formula tooltips and independent Linear Regression forecasts for one next year. Historical interpolation/backcasting affects ratio displays only.
- Loads trusted checked local pipelines for Logistic Regression, RBF SVM, Random Forest and MLP, with S1/S3/S5 histories and original/SMOTE/weighted experiments. It never trains on an uploaded report.
- Compares methods on the same test cohorts and provides local median-replacement sensitivity, Logistic Regression logit contributions, and clearly separate RF global importance.
- Exposes research results, ROC/PR/reliability plots, majority baselines and source-labelled historical cases.

## Important research boundaries

Vietnam First was investigated using actual public Parquet records. No compatible bankruptcy labels were found in those sources. The fallback uses original US accounting data (1999–2018) linked to explicit reference-year research outcome records. The raw repeated `failed` status is **not** a valid annual target. All 6,190 archive labels were uniquely linked; complete-ratio eligibility leaves 4,319 S1 / 3,638 S3 / 2,871 S5 samples. See [label audit and decision](docs/decisions/ADR-0001-dataset-selection.md).

Source labels follow the authors' next-year task definition, without independent court-filing dates. Publication timing is unknown, so evaluation is retrospective rather than strict point-in-time. Calibration/threshold selection use small held-out validation subsets. Models are not validated bankruptcy probabilities for Vietnam; absence of a detected signal is not a safety guarantee. Recent unlabeled PNJ 2020–2025 statements do not resolve the 2021–2025 labeled-training requirement.

## Contribute

Start at [AGENTS.md](AGENTS.md), [specifications](specs/INDEX.md), [architecture](docs/architecture.md) and [contribution workflow](CONTRIBUTING.md). Original user requirements are preserved in [master-project-prompt.txt](docs/master-project-prompt.txt). Future agents can use the [onboarding prompts](docs/agent-prompts.md). No Git repository/remote existed initially; no remote publication or push was performed.

Data attribution: Lombardo, Pellegrino, Adosoglou, Cagnoni, Pardalos & Poggi (2022), *Machine Learning for Bankruptcy Prediction in the American Stock Market: Dataset and Benchmarks*, [DOI 10.3390/fi14080244](https://doi.org/10.3390/fi14080244); source repository also requests citation of Pellegrino et al. (2024), *A Multi-Head LSTM Architecture for Bankruptcy Prediction with Time Series Accounting Data*, [DOI 10.3390/fi16030079](https://doi.org/10.3390/fi16030079). Vietnamese public data: Ngo Phu Thanh / thanhnp-uel v1.0.0, source links in provenance. Dataset licenses are separate from application code; original license texts are acquired with the download script.
