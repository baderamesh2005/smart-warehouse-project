"""
Loads the cleansed staging data (output of Phase 1) into the MySQL star
schema defined in schema.sql.

BEFORE RUNNING:
1. Open MySQL Workbench, connect to your local server, and run schema.sql.
2. Update the DB_CONFIG below with your MySQL Workbench connection details.
3. pip install mysql-connector-python sqlalchemy pandas
"""

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# ---- UPDATE THESE WITH YOUR MYSQL WORKBENCH CREDENTIALS ----
DB_CONFIG = {
    "user": "root",
    "password": "Bade@123",
    "host": "127.0.0.1",
    "port": 3306,
    "database": "smart_warehouse",
}

# Using URL.create() instead of an f-string safely handles special characters
# (like @, #, %, etc.) in the password.
CONN_URL = URL.create(
    "mysql+mysqlconnector",
    username=DB_CONFIG["user"],
    password=DB_CONFIG["password"],
    host=DB_CONFIG["host"],
    port=DB_CONFIG["port"],
    database=DB_CONFIG["database"],
)
CONN_STR = CONN_URL


def load_data():
    engine = create_engine(CONN_STR)

    sales = pd.read_csv("../phase1_ai_etl/staging_sales_clean.csv", parse_dates=["sale_date"])

    # Fill any remaining blanks in text columns (Phase 1 intentionally leaves
    # a small % of missing values to simulate messy source data)
    sales["customer_name"] = sales["customer_name"].fillna("Unknown Customer")
    sales["product"] = sales["product"].fillna("Unknown Product")
    sales["region"] = sales["region"].fillna("Unknown Region")

    # --- Build & load dimension tables (deduplicated) ---
    dim_customer = sales[["customer_name"]].drop_duplicates().reset_index(drop=True)
    dim_customer.index += 1
    dim_customer.index.name = "customer_key"
    dim_customer.reset_index().to_sql("Dim_Customer", engine, if_exists="append", index=False)

    dim_product = sales[["product"]].drop_duplicates().reset_index(drop=True)
    dim_product.columns = ["product_name"]
    dim_product.index += 1
    dim_product.index.name = "product_key"
    dim_product.reset_index().to_sql("Dim_Product", engine, if_exists="append", index=False)

    dim_region = sales[["region"]].drop_duplicates().reset_index(drop=True)
    dim_region.columns = ["region_name"]
    dim_region.index += 1
    dim_region.index.name = "region_key"
    dim_region.reset_index().to_sql("Dim_Region", engine, if_exists="append", index=False)

    dim_time = sales[["sale_date"]].drop_duplicates().reset_index(drop=True)
    dim_time.columns = ["full_date"]
    dim_time["day"] = dim_time["full_date"].dt.day
    dim_time["month"] = dim_time["full_date"].dt.month
    dim_time["quarter"] = dim_time["full_date"].dt.quarter
    dim_time["year"] = dim_time["full_date"].dt.year
    dim_time.index += 1
    dim_time.index.name = "time_key"
    dim_time.reset_index().to_sql("Dim_Time", engine, if_exists="append", index=False)

    # --- Build fact table by joining back to get surrogate keys ---
    cust_map = dict(zip(dim_customer["customer_name"], dim_customer.index))
    prod_map = dict(zip(dim_product["product_name"], dim_product.index))
    region_map = dict(zip(dim_region["region_name"], dim_region.index))
    time_map = dict(zip(dim_time["full_date"], dim_time.index))

    fact = pd.DataFrame({
        "transaction_id": sales["transaction_id"],
        "customer_key": sales["customer_name"].map(cust_map),
        "product_key": sales["product"].map(prod_map),
        "region_key": sales["region"].map(region_map),
        "time_key": sales["sale_date"].map(time_map),
        "quantity": sales["quantity"],
        "unit_price": sales["unit_price"],
        "total_amount": sales["total_amount"],
        "anomaly_flag": sales["anomaly_flag"],
    })
    fact.to_sql("Fact_Sales", engine, if_exists="append", index=False)

    print(f"Loaded {len(dim_customer)} customers, {len(dim_product)} products, "
          f"{len(dim_region)} regions, {len(dim_time)} dates, {len(fact)} fact rows.")


if __name__ == "__main__":
    load_data()