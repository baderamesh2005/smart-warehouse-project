"""
PHASE 2: Text-to-SQL Data Warehouse Querying
----------------------------------------------
Since no OpenAI/Anthropic API key is available, this module implements the
"semantic layer" concept from the assignment using a local, rule-based NLP
parser instead of LangChain/GPT-4. It still achieves the core goal: a
non-technical user types a plain English question and gets back a live SQL
result from the star schema.

This version connects directly to your real MySQL warehouse (built by
load_to_warehouse.py) instead of a local SQLite demo copy.
"""

import re
import pandas as pd
from sqlalchemy import create_engine, text
from load_to_warehouse import CONN_STR

# --------------------------------------------------------------------------
# SEMANTIC LAYER — business-friendly description of the star schema
# (lowercase table/column names to match MySQL on Windows)
# --------------------------------------------------------------------------
SEMANTIC_LAYER = {
    "fact_table": "fact_sales",
    "measures": {
        "sales": "total_amount", "revenue": "total_amount", "profit": "total_amount",
        "quantity": "quantity", "units": "quantity", "price": "unit_price",
    },
    "dimensions": {
        "region": {"table": "dim_region", "key": "region_key", "label_col": "region_name"},
        "product": {"table": "dim_product", "key": "product_key", "label_col": "product_name"},
        "customer": {"table": "dim_customer", "key": "customer_key", "label_col": "customer_name"},
        "time": {"table": "dim_time", "key": "time_key", "label_col": "full_date"},
    },
    "synonyms": {
        "region": ["region", "regions", "area", "territory"],
        "product": ["product", "products", "item", "items"],
        "customer": ["customer", "customers", "client", "clients"],
        "time": ["date", "month", "quarter", "year", "time"],
    },
}


def get_engine():
    return create_engine(CONN_STR)


def parse_question(question):
    """Rule-based NLP -> structured query intent (stand-in for an LLM call)."""
    q = question.lower()

    metric_col = "total_amount"
    agg = "SUM"
    for kw, col in SEMANTIC_LAYER["measures"].items():
        if kw in q:
            metric_col = col
            break
    if "average" in q or "avg" in q:
        agg = "AVG"
    elif "count" in q or "how many" in q:
        agg = "COUNT"

    group_dim = None
    for dim, synonyms in SEMANTIC_LAYER["synonyms"].items():
        if any(s in q for s in synonyms):
            group_dim = dim
            break

    order = None
    if any(w in q for w in ["highest", "top", "most", "best", "maximum"]):
        order = "DESC"
    elif any(w in q for w in ["lowest", "least", "worst", "minimum", "drop"]):
        order = "ASC"

    limit_match = re.search(r"top (\d+)", q)
    limit = int(limit_match.group(1)) if limit_match else (1 if order else None)

    filters = {}
    for region in ["north", "south", "east", "west", "central"]:
        if region in q:
            filters["region"] = region.title()
    for product in ["laptop", "smartphone", "tablet", "headphones", "monitor",
                     "keyboard", "mouse", "webcam", "printer", "router"]:
        if product in q:
            filters["product"] = product.title()

    return {
        "metric_col": metric_col, "agg": agg, "group_dim": group_dim,
        "order": order, "limit": limit, "filters": filters,
    }


def build_sql(intent):
    metric_col, agg = intent["metric_col"], intent["agg"]
    group_dim = intent["group_dim"]

    select_parts = []
    group_by = ""
    joins = []
    where_parts = ["1=1"]

    if group_dim and group_dim in SEMANTIC_LAYER["dimensions"]:
        dim = SEMANTIC_LAYER["dimensions"][group_dim]
        select_parts.append(f"d.{dim['label_col']} AS {group_dim}")
        joins.append(f"JOIN {dim['table']} d ON f.{dim['key']} = d.{dim['key']}")
        group_by = f"GROUP BY d.{dim['label_col']}"

    select_parts.append(f"{agg}(f.{metric_col}) AS {agg.lower()}_{metric_col}")

    for filt_dim, value in intent["filters"].items():
        dim = SEMANTIC_LAYER["dimensions"][filt_dim]
        alias = f"f_{filt_dim}"
        if not any(dim["table"] in j for j in joins):
            joins.append(f"JOIN {dim['table']} {alias} ON f.{dim['key']} = {alias}.{dim['key']}")
        else:
            alias = "d"
        where_parts.append(f"{alias}.{dim['label_col']} = '{value}'")

    sql = f"SELECT {', '.join(select_parts)} FROM fact_sales f "
    sql += " ".join(joins)
    sql += f" WHERE {' AND '.join(where_parts)} "
    sql += f" {group_by} "
    if intent["order"]:
        sql += f" ORDER BY {agg.lower()}_{metric_col} {intent['order']} "
    if intent["limit"]:
        sql += f" LIMIT {intent['limit']} "

    return sql.strip()


def ask(question, engine):
    intent = parse_question(question)
    sql = build_sql(intent)
    print(f"\nQ: {question}")
    print(f"Generated SQL:\n  {sql}")
    result = pd.read_sql(text(sql), engine)
    print("Result:")
    print(result.to_string(index=False))
    return result


if __name__ == "__main__":
    engine = get_engine()

    print("Connected to your live MySQL warehouse. Running sample natural language queries:")
    print("=" * 70)

    ask("Which region had the highest total sales?", engine)
    ask("What is the total revenue by product?", engine)
    ask("Show top 5 customers by revenue", engine)
    ask("What is the average quantity sold in the North region?", engine)
    ask("How many transactions were there for Laptop?", engine)
    ask("What is the total quantity sold by product?", engine)
    ask("Show top 3 regions by revenue", engine)
    ask("What is the average price in the East region?", engine)