# 🏭 Smart Warehouse — Generative BI Dashboard

> **AI-integrated data warehousing and business intelligence platform** for transforming raw warehouse data into clean datasets, SQL-ready warehouse data, interactive analytics, anomaly insights, and revenue forecasting.

![Smart Warehouse](https://img.shields.io/badge/Project-Smart%20Warehouse-blue)
![Python](https://img.shields.io/badge/Python-3.x-yellow?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit)
![SQL](https://img.shields.io/badge/SQL-Data%20Warehouse-lightgrey)
![Status](https://img.shields.io/badge/Status-Completed-success)

---

## 📌 Overview

**Smart Warehouse** is an end-to-end data engineering and business intelligence project that combines **ETL, data warehousing, text-to-SQL, anomaly detection, AI-generated insights, and predictive analytics** in one workflow.

The project takes raw sales and support-log data through multiple processing stages and presents the resulting business information through an interactive Streamlit dashboard.

### Project Pipeline

```text
Raw Data
   │
   ▼
┌──────────────────────┐
│ Phase 1: AI ETL      │
│ Cleaning & Anomalies │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Phase 2: Warehouse   │
│ + Text-to-SQL        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Phase 3: BI Dashboard│
│ Insights + Forecast  │
└──────────────────────┘
```

---

## ✨ Key Features

### 🧹 Phase 1 — AI ETL

- Cleans and prepares raw sales data.
- Processes support logs into structured data.
- Creates staging datasets for downstream analysis.
- Detects anomalous transactions.
- Separates suspicious records from clean analytical totals.

### 🗄️ Phase 2 — Text-to-SQL & Data Warehouse

- Defines the warehouse schema using SQL.
- Loads processed data into the warehouse.
- Converts natural-language business questions into SQL-oriented queries.
- Provides a demonstration database for analytical operations.

### 📊 Phase 3 — Generative BI Dashboard

The interactive dashboard provides:

- Total revenue
- Transaction count
- Average order value
- Anomalous transaction count
- Revenue by region
- Revenue by product
- Daily revenue trends
- AI-generated business insights
- Predictive revenue forecasting
- Interactive Region and Product filters
- Anomaly details from the ETL stage

---

## 🤖 AI & Analytics Layer

The dashboard combines descriptive, diagnostic, and predictive analytics.

### AI-Generated Insights

The dashboard can surface business observations such as:

- Revenue changes between different periods
- Best-performing regions
- Best-selling products
- Revenue concentration by product
- High variability in order values
- Number of anomalous transactions detected during ETL

### 🔮 Predictive Layer

The dashboard includes a **Next 30 Days Revenue Forecast** to provide an estimate of upcoming revenue based on historical sales trends.

---

## 📈 Dashboard

The dashboard contains interactive visualizations for:

| Analysis | Visualization |
|---|---|
| Revenue by Region | Bar Chart |
| Revenue by Product | Pie Chart |
| Daily Revenue | Time-Series Chart |
| Revenue Forecast | Predictive Time-Series Chart |
| Anomalies | Expandable anomaly section |
| Filters | Region & Product selectors |

---

## 🗂️ Project Structure

```text
smart_warehouse_project/
│
├── .gitignore
│
└── smart_warehouse/
    │
    ├── README.md
    ├── requirements.txt
    │
    ├── data/
    │   ├── generate_sample_data.py
    │   ├── raw_sales_dirty.csv
    │   └── support_logs.txt
    │
    ├── phase1_ai_etl/
    │   ├── cleanse_and_load.py
    │   ├── staging_sales_clean.csv
    │   └── staging_support_logs_structured.csv
    │
    ├── phase2_text_to_sql/
    │   ├── load_to_warehouse.py
    │   ├── schema.sql
    │   └── text_to_sql_engine.py
    │
    └── phase3_dashboard/
        └── app.py
```

---

## 🛠️ Technology Stack

- **Python** — Core development and data processing
- **Pandas** — Data cleaning and transformation
- **SQL** — Warehouse schema and analytical queries
- **SQLite** — Local warehouse/database demonstration
- **Streamlit** — Interactive BI dashboard
- **Data Visualization** — Revenue and trend analysis
- **Predictive Analytics** — Revenue forecasting
- **Generative/AI Layer** — Business insight generation and text-to-SQL workflow

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/baderamesh2005/smart-warehouse-project.git
cd smart-warehouse-project
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r smart_warehouse/requirements.txt
```

---

## ▶️ Running the Project

### Run the ETL pipeline

```powershell
python smart_warehouse/phase1_ai_etl/cleanse_and_load.py
```

### Run the Text-to-SQL / Warehouse component

```powershell
python smart_warehouse/phase2_text_to_sql/load_to_warehouse.py
```

### Launch the Streamlit dashboard

```powershell
streamlit run smart_warehouse/phase3_dashboard/app.py
```

After starting Streamlit, open the local URL displayed in the terminal.

---

## 📊 Business Insights

The dashboard is designed to help answer questions such as:

- Which region generates the most revenue?
- Which products contribute the most revenue?
- How is revenue changing over time?
- Are there unusual transactions affecting the analysis?
- What is the expected revenue for the next 30 days?
- What business trends can be identified automatically?

---

## 🎯 Project Objectives

1. Build an end-to-end data processing pipeline.
2. Clean and transform raw business data.
3. Detect anomalous transactions.
4. Store structured data in a warehouse-style database.
5. Support natural-language-to-SQL analytical workflows.
6. Build an interactive BI dashboard.
7. Generate automated business insights.
8. Add predictive revenue forecasting.

---

## 🚀 Future Enhancements

- Deploy the dashboard to the cloud.
- Add a conversational analytics chatbot.
- Connect to a production database.
- Add role-based dashboard access.
- Improve forecasting with additional business features.
- Add automated model evaluation and monitoring.
- Add CI/CD using GitHub Actions.

---

## 👨‍💻 Author

**Ramesh Bade**

Computer Science Engineering Student  
Interested in **AI, Data Science, Machine Learning, Data Engineering, and Business Intelligence**.

---

## ⭐ Project

If you find this project useful, consider giving the repository a ⭐ on GitHub.

**Repository:**  
https://github.com/baderamesh2005/smart-warehouse-project

---

## 📄 License

This project is intended for educational and portfolio purposes.
