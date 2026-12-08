# Architecture

FinSight is a local modular Python application. Streamlit is a presentation layer; business logic stays in `src/finsight`.

```mermaid
flowchart LR
  Sources[Immutable public source files] --> Adapters[Source adapters]
  Upload[CSV / XLS / XLSX upload] --> Import[Bounded import and field mapping]
  Adapters --> Schema[Normalized financial schema]
  Import --> Schema
  Schema --> Ratios[Shared ratio calculator]
  Ratios --> Charts[Plotly actual financial charts]
  Ratios --> Trends[Display estimates / next-year regression]
  Ratios --> Windows[Strict annual S1 / S3 / S5 windows]
  Anchors[Explicit source outcome anchors] --> Windows
  Windows --> Training[Chronological train / validation / test]
  Training --> Registry[Checksummed fitted pipelines]
  Windows --> Inference[Inference and local sensitivity]
  Registry --> Inference
  Inference --> UI[Vietnamese Streamlit UI]
  Charts --> UI
  Trends --> UI
```

`contracts.py`: schema/feature versions, field ordering and canonical tooltip definitions. `financial.py`: normalization, compatible merging, quality reports, shared calculations. `importers.py`: CSV/Excel/HTML input and documented variations. `datasets.py`: source-specific financial mappings and audited anonymous archive linkage. `features.py`: strict consecutive windows shared by training and inference. `trends.py`: separate display estimation and independent one-year ratio regression. `modeling.py`/`evaluation.py`: train-only preprocessing, imbalance methods and metrics. `prediction.py`: trusted registry loading, inference, explanations and comparison. `templates.py`: blank downloadable templates. `app/main.py`: bootstrap; `app/prediction_view.py`: prediction-first entry/result; `app/supporting_views.py`: secondary financial and research views. `workflow.py`: eligibility, explicit same-ticker annual supplementation and annual-only cache contexts. `scripts/`: reproducible offline stages after acquisition.

Data flow boundaries: actual statements remain unchanged after initial normalization; values derived from actual records keep field provenance. Estimated ratios and forecast ratios live in separate tables and never become bankruptcy features. Training target anchors never derive from financial thresholds or panel termination. Preprocessors and SMOTE see training only. Calibration uses a separate validation subset; test is never used for selection. Model manifests enforce ordered features and formula versions.

Storage: `data/raw` immutable source bytes; `data/processed` normalized/ratio/window/outcome tables; `data/metadata` provenance/profiles/exclusions; `data/samples` public-source statement export; `models` registry and full pipeline artifacts; `experiments` actual results/curves and private-to-checkout per-company predictions. Uploads remain in Streamlit session memory. No external LLM API, authentication, account database, cloud hosting, REST microservice or deployment is required.

UI uses native Streamlit components and theme settings, no generated images or fragile CSS selectors. Navigation: Nhập dữ liệu, Tổng quan, Chỉ số tài chính, Dự báo rủi ro, Mô hình ML. Source-backed PNJ exploration uses the same import-normalize-analysis services. Streamlit AppTest verifies session behavior; real headless desktop Chrome/Playwright verification with nine screenshots now passes; mobile/native dialogs remain unverified.


Current UI update (2026-12-08), superseding original navigation wording: app/main.py bootstraps prediction_view.py (primary upload/actual result) and supporting_views.py (secondary financial evidence and research). workflow.py owns explicit same-ticker annual supplementation and annual-only prediction contexts. Three destinations replace the earlier five-page flow; charts and source details are reached from the result. Real Chrome/Playwright desktop upload/model-switch/evidence verification passes with nine screenshots. See ADR-0003 and docs/ui/prediction-first-verification.md.
