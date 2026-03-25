# 🛡️ Data Validation Engine
### Automated Data Governance & Quality Audit Portal

## 📌 Project Overview
A professional-grade data management tool designed to automate the ingestion and validation of bulk datasets. This engine acts as a "Quality Gatekeeper," ensuring that only clean, compliant, and logically sound data is processed into production environments.

## ⚙️ Core Governance Features
- **Schema Enforcement:** Automatically detects missing or mismatched columns in uploaded CSV files.
- **Identity Validation:** Regex-based patterns to verify National ID formats and unique identifiers.
- **Financial Logic Audit:** Identifies anomalies such as negative currency values or illogical interest rates.
- **Temporal Consistency:** Flags "Future-dated" records that defy chronological logic.
- **Deduplication:** Scans batch uploads for internal redundancy to prevent database bloat.
- **Governance Thresholds:** Calculated rejection metrics to maintain a high "Data Quality Floor."

## 🚀 Technical Stack
- **Interface:** Streamlit (Python)
- **Processing:** Pandas DataFrames
- **Deployment:** Git / GitHub / Render
