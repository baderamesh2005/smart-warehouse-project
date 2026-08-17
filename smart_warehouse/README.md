# Smart Warehouse — AI-Integrated DWBI Activity

This project implements all 3 phases of the activity using **free/local
alternatives** to paid LLM APIs (fuzzy matching, scikit-learn, rule-based NLP,
and Prophet) — fully functional and demonstrating the same AI concepts
(schema mapping, anomaly detection, text-to-SQL, generative insights,
forecasting) that a GPT-4/LangChain version would.

## Project Structure
```
smart_warehouse/
├── data/
│   └── generate_sample_data.py      # Creates dirty sales CSV + support logs
├── phase1_ai_etl/
│   └── cleanse_and_load.py          # AI-ETL: schema mapping, typo fixing,
│                                     #  anomaly detection, text structuring
├── phase2_text_to_sql/
│   ├── schema.sql                   # MySQL star schema DDL
│   ├── load_to_warehouse.py         # Loads clean data into MySQL
│   └── text_to_sql_engine.py        # Rule-based Text-to-SQL semantic layer
├── phase3_dashboard/
│   └── app.py                       # Streamlit Generative BI dashboard
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## How to Run — Step by Step

### Step 0: Generate sample data
```bash
cd data
python3 generate_sample_data.py
```
Produces `raw_sales_dirty.csv` (300 rows, 3 mixed header formats, typos,
missing values, injected outliers) and `support_logs.txt` (60 unstructured
support tickets).

### Step 1: Run the AI-ETL pipeline
```bash
cd ../phase1_ai_etl
python3 cleanse_and_load.py
```
What it does:
- **Schema mapping**: fuzzy-matches inconsistent column names (`Cust_Name`,
  `customer_name`, `Client Name`) into one canonical schema.
- **Typo correction**: fixes things like `Smartpohne` → `Smartphone`.
- **Anomaly detection**: `IsolationForest` flags ~5% of transactions as
  outliers (inflated prices, negative quantities) *before* they'd be loaded
  into the warehouse staging layer.
- **Text structuring**: parses the unstructured support log lines into a
  structured table (ticket id, customer, product, region, issue type).

Outputs: `staging_sales_clean.csv`, `staging_support_logs_structured.csv`

### Step 2: Build the Data Warehouse (MySQL Workbench)
1. Open MySQL Workbench, connect to your local server.
2. Run `phase2_text_to_sql/schema.sql` — creates the star schema
   (`Fact_Sales`, `Dim_Customer`, `Dim_Product`, `Dim_Region`, `Dim_Time`).
3. Edit `DB_CONFIG` at the top of `load_to_warehouse.py` with your MySQL
   username/password, then run:
   ```bash
   python3 load_to_warehouse.py
   ```

### Step 3: Try Text-to-SQL querying
```bash
python3 text_to_sql_engine.py
```
This builds a local demo copy of the warehouse (SQLite, so it works without
your MySQL server) and runs sample natural-language questions like:
- *"Which region had the highest total sales?"*
- *"What is the total revenue by product?"*
- *"Show top 5 customers by revenue"*

To point this at your real MySQL warehouse instead, swap the
`get_engine()` call for the connection string in `load_to_warehouse.py`.
Feel free to type your own questions — call `ask("your question", engine)`.

### Step 4: Launch the Generative BI Dashboard
```bash
cd ../phase3_dashboard
streamlit run app.py
```
Opens an interactive dashboard with:
- Filters by region/product
- KPI cards
- **AI-generated natural-language insights** (trend %, top region/product,
  volatility, anomaly count) — auto-written from the underlying statistics
- Revenue by region/product charts, daily trend
- **30-day revenue forecast** using Facebook Prophet, plotted with a
  confidence interval

## Upgrading to Real LLM APIs
If you get an OpenAI or Anthropic API key later, the three "AI" components
can be swapped for real LLM calls with the same input/output shape:

| Component | Current (free) | Upgrade to |
|---|---|---|
| Schema mapping / typo fix | `thefuzz` fuzzy matching | LLM prompt: "map these columns to schema X" |
| Text-to-SQL | Rule-based parser in `text_to_sql_engine.py` | LangChain `create_sql_agent` + GPT-4 |
| Insight generation | Template strings in `app.py` | LLM prompt: "summarize these stats in 3 bullets" |

The surrounding pipeline (ETL → warehouse → dashboard) doesn't need to
change — only the function bodies get replaced with API calls.
