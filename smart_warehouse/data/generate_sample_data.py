"""
Generates realistic 'dirty' sample data for the AI-ETL activity:
1. raw_sales_dirty.csv  -> messy transactional sales data (typos, inconsistent
   column names, missing values, outliers)
2. support_logs.txt     -> unstructured customer support text logs
"""

import random
import csv
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()
random.seed(42)
Faker.seed(42)

REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = ["Laptop", "Smartphone", "Tablet", "Headphones", "Monitor",
            "Keyboard", "Mouse", "Webcam", "Printer", "Router"]

# Deliberately inconsistent header variants used across "batches" of the file
# to simulate data coming from different source systems (POS system, e-commerce
# platform, regional office spreadsheets, etc.)
HEADER_VARIANTS = [
    ["TransID", "Cust_Name", "Prod", "Qty", "Unit_Price", "Region", "Sale_Date"],
    ["transaction_id", "customer_name", "product", "quantity", "price", "region", "date"],
    ["Transaction ID", "Client Name", "Item", "Qty.", "Unit Cost", "Area", "Sold On"],
]

def typo(text):
    """Randomly introduce a typo into a string."""
    if len(text) < 4 or random.random() > 0.25:
        return text
    idx = random.randint(1, len(text) - 2)
    chars = list(text)
    chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    return "".join(chars)


def generate_sales_rows(n=300):
    rows = []
    start_date = datetime(2024, 1, 1)
    for i in range(1, n + 1):
        trans_id = f"TXN{i:05d}"
        name = fake.name()
        if random.random() < 0.15:
            name = typo(name)
        product = random.choice(PRODUCTS)
        if random.random() < 0.1:
            product = typo(product)
        qty = random.randint(1, 10)
        price = round(random.uniform(15, 1500), 2)

        # Inject anomalies (~4% of rows) - wildly wrong prices/quantities
        if random.random() < 0.04:
            price = price * random.choice([50, 80, 120])
        if random.random() < 0.02:
            qty = random.choice([500, 999, -5])

        region = random.choice(REGIONS)
        if random.random() < 0.08:
            region = region.lower()  # inconsistent casing

        sale_date = start_date + timedelta(days=random.randint(0, 500))
        date_str = sale_date.strftime("%Y-%m-%d")
        if random.random() < 0.1:
            date_str = sale_date.strftime("%d/%m/%Y")  # inconsistent date format

        # Randomly blank out a field to simulate missing data (~5%)
        row = [trans_id, name, product, qty, price, region, date_str]
        if random.random() < 0.05:
            blank_idx = random.randint(1, 5)
            row[blank_idx] = ""

        rows.append(row)
    return rows


def write_dirty_csv(path, n=300):
    rows = generate_sales_rows(n)
    # Split rows across the 3 header variants to simulate merged multi-source exports
    chunk = n // len(HEADER_VARIANTS)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for i, header in enumerate(HEADER_VARIANTS):
            writer.writerow(header)
            start = i * chunk
            end = (i + 1) * chunk if i < len(HEADER_VARIANTS) - 1 else n
            for row in rows[start:end]:
                writer.writerow(row)
    print(f"Wrote {n} dirty sales rows to {path}")


SUPPORT_TEMPLATES = [
    "Ticket #{tid} - Customer {name} reported that the {product} arrived damaged. Region: {region}. Requesting refund.",
    "Ticket #{tid} - {name} from {region} region says {product} is not powering on. Wants replacement ASAP!!",
    "Ticket #{tid} - Complaint from {name}: delivery of {product} delayed by 2 weeks, very unhappy.",
    "Ticket #{tid} - {name} asking about warranty coverage for {product} purchased last month in {region}.",
    "Ticket #{tid} - Positive feedback: {name} loves the new {product}, praised fast shipping to {region}.",
    "Ticket #{tid} - {name} unable to install drivers for {product}. Needs tech support callback.",
    "Ticket #{tid} - Billing issue: {name} was double charged for {product} order, region {region}.",
]


def write_support_logs(path, n=60):
    with open(path, "w", encoding="utf-8") as f:
        for i in range(1, n + 1):
            template = random.choice(SUPPORT_TEMPLATES)
            line = template.format(
                tid=1000 + i,
                name=fake.name(),
                product=random.choice(PRODUCTS),
                region=random.choice(REGIONS),
            )
            f.write(line + "\n")
    print(f"Wrote {n} support log entries to {path}")


if __name__ == "__main__":
    write_dirty_csv("raw_sales_dirty.csv", n=300)
    write_support_logs("support_logs.txt", n=60)
