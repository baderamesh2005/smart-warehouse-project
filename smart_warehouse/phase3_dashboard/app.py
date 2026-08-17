"""
PHASE 3: Automated Dashboarding & Generative BI
--------------------------------------------------
Run with:  streamlit run app.py

Reads the cleansed data from Phase 1, presents standard charts, and adds two
AI-driven features:
  1. AUTOMATED INSIGHT GENERATION - a template-based NL generator (free
     alternative to an LLM call) that turns statistics (trends, std dev,
     anomalies) into readable bullet-point summaries.
  2. PREDICTIVE DW LAYER - Facebook Prophet forecasts next month's sales,
     plotted directly on the dashboard alongside historical data.
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from prophet import Prophet

st.set_page_config(page_title="Smart Warehouse — Generative BI", layout="wide")

# --------------------------------------------------------------------------
# Load cleansed data (output of Phase 1)
# --------------------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("../phase1_ai_etl/staging_sales_clean.csv", parse_dates=["sale_date"])
    return df


df = load_data()

st.title("📊 Smart Warehouse — Generative BI Dashboard")
st.caption("AI-Integrated Activity · Data Warehousing & Business Intelligence")

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
regions = st.sidebar.multiselect("Region", sorted(df["region"].dropna().unique()),
                                  default=sorted(df["region"].dropna().unique()))
products = st.sidebar.multiselect("Product", sorted(df["product"].dropna().unique()),
                                   default=sorted(df["product"].dropna().unique()))
include_anomalies = st.sidebar.checkbox("Include anomalous transactions", value=False)

filtered = df[df["region"].isin(regions) & df["product"].isin(products)]
if not include_anomalies:
    filtered = filtered[filtered["anomaly_flag"] == "NORMAL"]

# --------------------------------------------------------------------------
# KPI Row
# --------------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${filtered['total_amount'].sum():,.0f}")
col2.metric("Transactions", f"{len(filtered):,}")
col3.metric("Avg Order Value", f"${filtered['total_amount'].mean():,.2f}")
col4.metric("Anomalies Flagged", f"{(df['anomaly_flag'] == 'ANOMALY').sum()}")

# --------------------------------------------------------------------------
# AUTOMATED INSIGHT GENERATION (Generative BI feature #1)
# --------------------------------------------------------------------------
def generate_insights(data):
    insights = []

    # Trend: compare first half vs second half of date range
    data_sorted = data.sort_values("sale_date")
    mid = data_sorted["sale_date"].median()
    first_half = data_sorted[data_sorted["sale_date"] <= mid]["total_amount"].sum()
    second_half = data_sorted[data_sorted["sale_date"] > mid]["total_amount"].sum()
    if first_half > 0:
        pct_change = ((second_half - first_half) / first_half) * 100
        direction = "increased" if pct_change > 0 else "decreased"
        insights.append(f"📈 Revenue **{direction} by {abs(pct_change):.1f}%** in the second half "
                         f"of the observed period compared to the first half.")

    # Best / worst region
    by_region = data.groupby("region")["total_amount"].sum().sort_values(ascending=False)
    if len(by_region) > 1:
        insights.append(f"🏆 **{by_region.index[0]}** is the top-performing region with "
                         f"${by_region.iloc[0]:,.0f} in revenue, while **{by_region.index[-1]}** "
                         f"trails at ${by_region.iloc[-1]:,.0f}.")

    # Best product
    by_product = data.groupby("product")["total_amount"].sum().sort_values(ascending=False)
    if len(by_product) > 0:
        share = (by_product.iloc[0] / by_product.sum()) * 100
        insights.append(f"🛒 **{by_product.index[0]}** is the best-selling product, "
                         f"accounting for **{share:.1f}%** of total revenue.")

    # Volatility (std deviation) callout
    std_dev = data["total_amount"].std()
    mean_val = data["total_amount"].mean()
    if mean_val > 0:
        cv = (std_dev / mean_val) * 100
        volatility = "high" if cv > 80 else "moderate" if cv > 40 else "low"
        insights.append(f"📊 Order values show **{volatility} volatility** "
                         f"(std dev ${std_dev:,.0f} vs mean ${mean_val:,.0f}).")

    # Anomaly callout
    n_anom = (df["anomaly_flag"] == "ANOMALY").sum()
    if n_anom > 0:
        insights.append(f"⚠️ **{n_anom} anomalous transactions** were detected and excluded "
                         f"from clean totals (unusually high/low price or quantity).")

    return insights


st.subheader("🤖 AI-Generated Insights")
for point in generate_insights(filtered):
    st.markdown(f"- {point}")

st.divider()

# --------------------------------------------------------------------------
# Standard charts
# --------------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Revenue by Region")
    fig = px.bar(filtered.groupby("region", as_index=False)["total_amount"].sum(),
                 x="region", y="total_amount", color="region")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Revenue by Product")
    fig2 = px.pie(filtered.groupby("product", as_index=False)["total_amount"].sum(),
                   names="product", values="total_amount")
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Daily Revenue Trend")
daily = filtered.groupby("sale_date", as_index=False)["total_amount"].sum().sort_values("sale_date")
fig3 = px.line(daily, x="sale_date", y="total_amount")
st.plotly_chart(fig3, use_container_width=True)

# --------------------------------------------------------------------------
# PREDICTIVE DW LAYER — Prophet forecast (Generative BI feature #2)
# --------------------------------------------------------------------------
st.subheader("🔮 Predictive Layer — Next 30 Days Revenue Forecast")

prophet_df = daily.rename(columns={"sale_date": "ds", "total_amount": "y"})

if len(prophet_df) >= 10:
    model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
    model.fit(prophet_df)
    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=prophet_df["ds"], y=prophet_df["y"],
                               mode="markers", name="Historical Revenue"))
    fig4.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat"],
                               mode="lines", name="Forecast"))
    fig4.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat_upper"],
                               mode="lines", line=dict(width=0), showlegend=False))
    fig4.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat_lower"],
                               mode="lines", line=dict(width=0), fill="tonexty",
                               name="Confidence Interval"))
    st.plotly_chart(fig4, use_container_width=True)

    next_30_total = forecast.tail(30)["yhat"].sum()
    st.info(f"📅 **Forecasted revenue for the next 30 days: ${next_30_total:,.0f}**")
else:
    st.warning("Not enough historical data points for a reliable forecast.")

st.divider()
with st.expander("View Anomalies Detected in ETL (Phase 1)"):
    st.dataframe(df[df["anomaly_flag"] == "ANOMALY"])
