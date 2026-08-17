"""
PHASE 1: Automated Data Ingestion & Cleansing (AI-ETL)
--------------------------------------------------------
Since no paid LLM API key is available, this script demonstrates the same
capability an LLM-based pipeline would provide, using free/local techniques:

  1. SCHEMA MAPPING   -> fuzzy string matching (thefuzz) maps inconsistent
                          column names (e.g. "Cust_Name", "customer_name",
                          "Client Name") to a single canonical schema.
  2. TYPO CORRECTION   -> fuzzy matching against a known "dictionary" of valid
                          product names / regions fixes typos like
                          "Smartpohne" -> "Smartphone".
  3. STRUCTURING       -> unstructured support-log text is parsed with regex/
                          NLP-style pattern extraction into a structured
                          DataFrame (ticket id, customer, product, region,
                          issue type) - the same output an LLM extraction
                          call (e.g. using function-calling / instructor)
                          would produce.
  4. ANOMALY DETECTION -> scikit-learn IsolationForest flags outlier
                          transactions (e.g. wildly inflated prices or
                          impossible quantities) before they reach the
                          Data Warehouse staging layer.

NOTE: If you DO have an OpenAI/Anthropic API key, swap the `fuzzy_map_columns`
and `structure_support_logs` functions for real LLM calls (see the
`llm_version_reference.py` file for a drop-in example).
"""

import re
import csv as csv_module
import pandas as pd
import numpy as np
from thefuzz import process, fuzz
from sklearn.ensemble import IsolationForest

pd.set_option("display.width", 140)

# --------------------------------------------------------------------------
# 1. CANONICAL SCHEMA + REFERENCE VOCAB (this is what an LLM would "know"
#    from a prompt describing the target schema; here we encode it directly)
# --------------------------------------------------------------------------
CANONICAL_COLUMNS = {
    "transaction_id": ["TransID", "transaction_id", "Transaction ID", "trans_id", "TxnID"],
    "customer_name":  ["Cust_Name", "customer_name", "Client Name", "Customer", "name"],
    "product":        ["Prod", "product", "Item", "Product Name"],
    "quantity":       ["Qty", "quantity", "Qty.", "Quantity"],
    "unit_price":     ["Unit_Price", "price", "Unit Cost", "UnitPrice"],
    "region":         ["Region", "region", "Area", "Territory"],
    "sale_date":      ["Sale_Date", "date", "Sold On", "SaleDate"],
}

VALID_PRODUCTS = ["Laptop", "Smartphone", "Tablet", "Headphones", "Monitor",
                   "Keyboard", "Mouse", "Webcam", "Printer", "Router"]
VALID_REGIONS = ["North", "South", "East", "West", "Central"]


def fuzzy_map_columns(raw_columns):
    """Map arbitrary source column names to the canonical schema using fuzzy matching."""
    mapping = {}
    for raw_col in raw_columns:
        best_match, best_score, best_canonical = None, 0, None
        for canonical, variants in CANONICAL_COLUMNS.items():
            match, score = process.extractOne(raw_col, variants, scorer=fuzz.token_sort_ratio)
            if score > best_score:
                best_match, best_score, best_canonical = match, score, canonical
        mapping[raw_col] = best_canonical if best_score >= 60 else raw_col
    return mapping


def fuzzy_correct(value, valid_list, threshold=75):
    """Correct typos by matching against a known list of valid values."""
    if not isinstance(value, str) or value.strip() == "":
        return value
    match, score = process.extractOne(value.strip().title(), valid_list, scorer=fuzz.ratio)
    return match if score >= threshold else value


def parse_dirty_multi_header_csv(path):
    """
    The raw file has THREE different header blocks mixed together (simulating
    multiple source systems). We detect each header block, map its columns to
    the canonical schema, and concatenate everything into one clean DataFrame.
    """
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.rstrip("\n").rstrip("\r") for line in f]

    all_headers = set()
    for canonical, variants in CANONICAL_COLUMNS.items():
        all_headers.update(v.lower() for v in variants)

    blocks = []
    current_header = None
    current_rows = []
    for line in lines:
        cells = next(csv_module.reader([line]))
        first_cell_lower = cells[0].strip().lower()
        is_header = any(first_cell_lower == h.lower() or first_cell_lower in
                         [v.lower() for v in CANONICAL_COLUMNS["transaction_id"]]
                         for h in [cells[0]])
        # Detect header rows: first cell looks like a transaction-id column name
        if cells[0].strip() in CANONICAL_COLUMNS["transaction_id"] or \
           any(fuzz.ratio(cells[0].strip().lower(), v.lower()) > 80 for v in CANONICAL_COLUMNS["transaction_id"]):
            if current_header is not None:
                blocks.append((current_header, current_rows))
            current_header = cells
            current_rows = []
        else:
            if current_header is not None and len(cells) == len(current_header):
                current_rows.append(cells)
    if current_header is not None:
        blocks.append((current_header, current_rows))

    frames = []
    for header, rows in blocks:
        col_map = fuzzy_map_columns(header)
        canonical_header = [col_map[c] for c in header]
        df_block = pd.DataFrame(rows, columns=canonical_header)
        frames.append(df_block)

    df = pd.concat(frames, ignore_index=True)
    return df[["transaction_id", "customer_name", "product", "quantity",
               "unit_price", "region", "sale_date"]]


def clean_dataframe(df):
    df = df.copy()

    # --- Typo correction on categorical fields ---
    df["product"] = df["product"].apply(lambda v: fuzzy_correct(v, VALID_PRODUCTS))
    df["region"] = df["region"].apply(lambda v: fuzzy_correct(v, VALID_REGIONS))

    # --- Normalize date formats (handles both YYYY-MM-DD and DD/MM/YYYY) ---
    def parse_date(d):
        if not isinstance(d, str) or d.strip() == "":
            return pd.NaT
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return pd.to_datetime(d, format=fmt)
            except ValueError:
                continue
        return pd.to_datetime(d, errors="coerce")

    df["sale_date"] = df["sale_date"].apply(parse_date)

    # --- Numeric coercion + missing value handling ---
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    # Impute missing quantity with median, drop rows with no price (can't recover)
    df["quantity"] = df["quantity"].fillna(df["quantity"].median())
    df = df.dropna(subset=["unit_price"]).reset_index(drop=True)

    df["total_amount"] = df["quantity"] * df["unit_price"]
    return df


# --------------------------------------------------------------------------
# ANOMALY DETECTION - flags outliers BEFORE they hit the staging layer
# --------------------------------------------------------------------------
def detect_anomalies(df, contamination=0.05):
    df = df.copy()
    features = df[["quantity", "unit_price", "total_amount"]].copy()

    model = IsolationForest(contamination=contamination, random_state=42)
    df["anomaly_flag"] = model.fit_predict(features)  # -1 = anomaly, 1 = normal
    df["anomaly_flag"] = df["anomaly_flag"].map({1: "NORMAL", -1: "ANOMALY"})
    return df


# --------------------------------------------------------------------------
# UNSTRUCTURED TEXT -> STRUCTURED DATA (support logs)
# --------------------------------------------------------------------------
ISSUE_PATTERNS = {
    "damaged_product":   r"arrived damaged",
    "refund_request":    r"refund",
    "not_powering_on":   r"not powering on",
    "delivery_delay":    r"delayed",
    "warranty_inquiry":  r"warranty",
    "positive_feedback":  r"loves|praised|Positive feedback",
    "driver_issue":      r"install drivers|tech support",
    "billing_issue":     r"double charged|Billing issue",
}


def structure_support_logs(path):
    """Parse unstructured support ticket text into a structured DataFrame."""
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            ticket_match = re.search(r"Ticket #(\d+)", line)
            ticket_id = ticket_match.group(1) if ticket_match else None

            name_match = re.search(r"(?:Customer |from )?([A-Z][a-z]+(?: [A-Z][a-z]+){1,3})", line)
            customer = name_match.group(1) if name_match else None

            product_match = next((p for p in VALID_PRODUCTS if p in line), None)
            region_match = next((r for r in VALID_REGIONS if r in line), None)

            issue_type = next((k for k, pat in ISSUE_PATTERNS.items()
                                if re.search(pat, line, re.IGNORECASE)), "other")

            records.append({
                "ticket_id": ticket_id,
                "customer_name": customer,
                "product": product_match,
                "region": region_match,
                "issue_type": issue_type,
                "raw_text": line,
            })
    return pd.DataFrame(records)


if __name__ == "__main__":
    print("=" * 70)
    print("PHASE 1: AI-ETL — Cleansing raw sales data")
    print("=" * 70)

    raw_df = parse_dirty_multi_header_csv("../data/raw_sales_dirty.csv")
    print(f"\nRaw rows parsed (from 3 mixed source schemas): {len(raw_df)}")
    print(raw_df.head(5))

    clean_df = clean_dataframe(raw_df)
    print(f"\nCleaned rows (typos fixed, dates normalized, nulls handled): {len(clean_df)}")
    print(clean_df.head(5))

    flagged_df = detect_anomalies(clean_df)
    anomalies = flagged_df[flagged_df["anomaly_flag"] == "ANOMALY"]
    print(f"\nAnomalies detected: {len(anomalies)} / {len(flagged_df)} rows")
    print(anomalies[["transaction_id", "product", "quantity", "unit_price", "total_amount"]].head(10))

    flagged_df.to_csv("staging_sales_clean.csv", index=False)
    print("\nSaved cleansed + flagged data -> staging_sales_clean.csv")

    print("\n" + "=" * 70)
    print("PHASE 1: Structuring unstructured support logs")
    print("=" * 70)
    logs_df = structure_support_logs("../data/support_logs.txt")
    print(logs_df.head(10))
    logs_df.to_csv("staging_support_logs_structured.csv", index=False)
    print(f"\nSaved structured logs -> staging_support_logs_structured.csv ({len(logs_df)} tickets)")
