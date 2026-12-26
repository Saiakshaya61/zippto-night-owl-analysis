
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# Load dashboard data
df = pd.read_csv("zippto_dashboard_data.csv.gz", compression="gzip")
df["created_at"] = pd.to_datetime(df["created_at"])

# Dashboard heading
st.title("🌙 ZIPTTO | NIGHT OWL ANALYTICS")
st.subheader("Late-Night Business Performance Dashboard")
st.caption(
    "An analytical view of demand, customer behaviour "
    "and profitability across four Indian cities."
)

st.divider()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = st.sidebar.multiselect(
    "Select City",
    sorted(df["city"].unique()),
    default=sorted(df["city"].unique())
)

time_bands = st.sidebar.multiselect(
    "Select Time Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

filtered = df[
    (df["city"].isin(cities)) &
    (df["time_band"].isin(time_bands))
].copy()

# KPI calculations
total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean() if total_orders else 0
night_share = (
    (filtered["time_band"] == "Night").mean() * 100
    if total_orders else 0
)

# Fixed night store costs for selected cities and period
night_orders = filtered[filtered["time_band"] == "Night"]
number_of_nights = (
    (df["created_at"].max().date() -
     df["created_at"].min().date()).days + 1
)

fixed_cost = (
    len(cities) * 4 * number_of_nights * 2300
    if "Night" in time_bands else 0
)

final_contribution = (
    filtered["contribution_before_store"].sum() - fixed_cost
)

margin_per_order = (
    final_contribution / total_orders if total_orders else 0
)

# KPI cards
st.subheader("Executive Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Gross GMV", f"₹{total_gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")
c4.metric("Night Order Share", f"{night_share:.2f}%")
c5.metric("Contribution / Order", f"₹{margin_per_order:,.2f}")

st.divider()

# City performance
st.subheader("City Performance Analysis")

city_data = filtered.groupby("city").agg(
    Orders=("order_id", "count"),
    GMV=("gmv", "sum"),
    Contribution=("contribution_before_store", "sum")
).reset_index()

fig_city = px.bar(
    city_data,
    x="city",
    y="GMV",
    color="city",
    title="Gross Merchandise Value by City",
    labels={"GMV": "Gross GMV (₹)", "city": "City"}
)

st.plotly_chart(fig_city, use_container_width=True)

# Day vs Night comparison
st.subheader("Day vs Night Analysis")

band_data = filtered.groupby("time_band").agg(
    Orders=("order_id", "count"),
    Contribution=("contribution_before_store", "sum")
).reset_index()

fig_band = px.bar(
    band_data,
    x="time_band",
    y="Orders",
    color="time_band",
    title="Delivered Orders: Day vs Night"
)

st.plotly_chart(fig_band, use_container_width=True)

# Hourly demand
st.subheader("Hourly Demand Trends")

hour_data = filtered.groupby("hour").size().reset_index(name="Orders")

fig_hour = px.line(
    hour_data,
    x="hour",
    y="Orders",
    markers=True,
    title="Order Volume by Hour"
)

st.plotly_chart(fig_hour, use_container_width=True)

st.caption(
    "Zippto Night Owl Analytics | Data period: "
    "September 28 – November 22, 2026"
)
