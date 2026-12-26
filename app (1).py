%%writefile app.py

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    data = pd.read_csv(
    "zippto_dashboard_data.csv.gz",
    compression="gzip"
)
    data["created_at"] = pd.to_datetime(data["created_at"])
    return data

df = load_data()

STORE_COST = 2300
STORES_PER_CITY = 4

# =====================================================
# 3. PROFESSIONAL DESIGN
# =====================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #F7F9FE !important;
    color: #172554 !important;
}

[data-testid="stAppViewContainer"] {
    background: #F7F9FE !important;
}

/* Main content */
[data-testid="stMain"] {
    background: #F7F9FE !important;
}

/* Header */
[data-testid="stHeader"] {
    background: #F7F9FE !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #EAF0FF !important;
    border-right: 1px solid #DCE5F5;
}

/* Main title */
h1 {
    color: #172554 !important;
    font-size: 34px !important;
    font-weight: 800 !important;
}

/* Section headings */
h2, h3 {
    color: #243B70 !important;
    font-weight: 700 !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    background: #FFFFFF !important;
    padding: 22px 18px !important;
    border-radius: 16px !important;
    border: 1px solid #E5EAF5 !important;
    box-shadow: 0 4px 14px rgba(37, 70, 130, 0.06) !important;
}

/* KPI labels */
[data-testid="stMetricLabel"] {
    color: #71809D !important;
    font-size: 13px !important;
}

/* KPI values */
[data-testid="stMetricValue"] {
    color: #172554 !important;
    font-weight: 800 !important;
}

/* General text */
p, label {
    color: #475569;
}

/* Tables */
[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #E2E8F0 !important;
}

</style>
""", unsafe_allow_html=True)

# Chart defaults
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    "#536DFE",
    "#18B6A4",
    "#9B7BFA",
    "#F59E0B"
]

# =====================================================
# 4. HEADER
# =====================================================

st.title("🌙 Zippto Night Owl Analytics")

st.markdown(
    "**Late-Night Business Performance Dashboard**"
)

st.caption(
    "Track demand. Understand customers. Improve profitability."
)

st.divider()

# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("## ZIPTTO")
st.sidebar.caption("Night Owl Analytics")
st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

city_options = sorted(df["city"].dropna().unique())
week_options = sorted(df["week"].dropna().unique())

cities = st.sidebar.multiselect(
    "Select City",
    city_options,
    default=city_options
)

bands = st.sidebar.multiselect(
    "Time Band",
    ["Day", "Night"],
    default=["Day", "Night"]
)

weeks = st.sidebar.multiselect(
    "Select Week",
    week_options,
    default=week_options
)

groups = st.sidebar.multiselect(
    "Experiment Group",
    sorted(df["experiment_group"].dropna().unique()),
    default=sorted(df["experiment_group"].dropna().unique())
)

if not cities or not bands or not weeks or not groups:
    st.warning("Please select at least one option in every filter.")
    st.stop()

filtered = df[
    df["city"].isin(cities)
    & df["time_band"].isin(bands)
    & df["week"].isin(weeks)
    & df["experiment_group"].isin(groups)
].copy()

if filtered.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

# =====================================================
# 6. FIXED NIGHT STORE COST
# =====================================================

# Count calendar dates in the selected weeks.
# This includes store-nights with zero orders.

date_data = df[["created_at", "week"]].copy()
date_data["date"] = date_data["created_at"].dt.date

selected_dates = date_data[
    date_data["week"].isin(weeks)
]["date"].nunique()

night_store_cost = (
    len(cities)
    * STORES_PER_CITY
    * selected_dates
    * STORE_COST
)

if "Night" not in bands:
    night_store_cost = 0

night_data = filtered[
    filtered["time_band"] == "Night"
]

# =====================================================
# 7. EXECUTIVE OVERVIEW
# =====================================================

st.header("01 | Executive Overview")

total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()

aov = filtered["gmv"].mean()

on_time_rate = (
    filtered["on_time"].mean() * 100
)

final_contribution = (
    filtered["contribution_before_store"].sum()
    - night_store_cost
)

margin_per_order = (
    final_contribution / total_orders
)

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

k2.metric(
    "Gross GMV",
    f"₹{total_gmv/100000:.2f} L"
)

k3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

k4.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

k5.metric(
    "Contribution / Order",
    f"₹{margin_per_order:,.2f}"
)

st.divider()

# =====================================================
# 8. CITY PERFORMANCE
# =====================================================

st.header("02 | City Performance")

city_data = filtered.groupby("city").agg(
    Orders=("order_id", "count"),
    GMV=("gmv", "sum"),
    Revenue=("net_revenue", "sum"),
    Variable_Contribution=(
        "contribution_before_store", "sum"
    )
).reset_index()

city_data["Variable Margin / Order"] = (
    city_data["Variable_Contribution"]
    / city_data["Orders"]
)

c1, c2 = st.columns(2)

with c1:

    fig = px.bar(
        city_data,
        x="city",
        y="GMV",
        color="city",
        title="Gross Merchandise Value by City",
        text_auto=".2s"
    )

    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

with c2:

    fig = px.bar(
        city_data,
        x="city",
        y="Orders",
        color="city",
        title="Delivered Orders by City"
    )

    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city_data,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# 9. DAY VS NIGHT ANALYSIS
# =====================================================

st.header("03 | Day vs Night Analysis")

band_data = filtered.groupby("time_band").agg(
    Orders=("order_id", "count"),
    GMV=("gmv", "sum"),
    AOV=("gmv", "mean"),
    Contribution=("contribution_before_store", "sum"),
    On_Time=("on_time", "mean")
).reset_index()

band_data["On-Time Rate"] = band_data["On_Time"] * 100

band_data["Fixed Store Cost"] = 0

if "Night" in bands:

    band_data.loc[
        band_data["time_band"] == "Night",
        "Fixed Store Cost"
    ] = night_store_cost

band_data["Final Contribution"] = (
    band_data["Contribution"]
    - band_data["Fixed Store Cost"]
)

band_data["Margin / Order"] = (
    band_data["Final Contribution"]
    / band_data["Orders"]
)

c1, c2 = st.columns(2)

with c1:

    fig = px.bar(
        band_data,
        x="time_band",
        y="Orders",
        color="time_band",
        title="Day vs Night Order Volume"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:

    fig = px.bar(
        band_data,
        x="time_band",
        y="Margin / Order",
        color="time_band",
        title="Contribution Margin per Order"
    )

    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    band_data,
    use_container_width=True,
    hide_index=True
)

st.divider()

# =====================================================
# 10. HOURLY DEMAND TRENDS
# =====================================================

st.header("04 | Hourly Demand Trends")

hour_data = filtered.groupby("hour").agg(
    Orders=("order_id", "count"),
    GMV=("gmv", "sum"),
    Contribution=("contribution_before_store", "sum")
).reset_index()

hour_data["Contribution / Order"] = (
    hour_data["Contribution"] / hour_data["Orders"]
)

c1, c2 = st.columns(2)

with c1:

    fig = px.line(
        hour_data,
        x="hour",
        y="Orders",
        markers=True,
        title="Hourly Order Trend"
    )

    fig.update_traces(line_width=3)
    st.plotly_chart(fig, use_container_width=True)

with c2:

    fig = px.bar(
        hour_data,
        x="hour",
        y="Contribution / Order",
        title="Hourly Variable Contribution"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# 11. CUSTOMER BEHAVIOUR
# =====================================================

st.header("05 | Customer Behaviour")

customer_data = filtered.groupby("customer_id").agg(
    Total_Orders=("order_id", "count"),
    Night_Orders=(
        "time_band",
        lambda x: (x == "Night").sum()
    )
).reset_index()

repeat_rate = (
    (customer_data["Total_Orders"] >= 2).mean() * 100
)

night_customers = customer_data[
    customer_data["Night_Orders"] > 0
]

night_repeat_rate = (
    (night_customers["Night_Orders"] >= 2).mean() * 100
    if len(night_customers) else 0
)

c1, c2 = st.columns(2)

c1.metric(
    "Repeat Customer Rate",
    f"{repeat_rate:.2f}%"
)

c2.metric(
    "Night Repeat Rate",
    f"{night_repeat_rate:.2f}%"
)

fig = px.histogram(
    customer_data,
    x="Total_Orders",
    nbins=20,
    title="Customer Order Frequency"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# 12. DELIVERY PERFORMANCE
# =====================================================

st.header("06 | Delivery Performance")

delivery_data = filtered.groupby("time_band").agg(
    On_Time_Rate=("on_time", "mean"),
    Average_Delivery_Time=(
        "delivered_minutes", "mean"
    )
).reset_index()

delivery_data["On_Time_Rate"] *= 100

c1, c2 = st.columns(2)

with c1:

    fig = px.bar(
        delivery_data,
        x="time_band",
        y="On_Time_Rate",
        color="time_band",
        title="On-Time Delivery Rate"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:

    fig = px.bar(
        delivery_data,
        x="time_band",
        y="Average_Delivery_Time",
        color="time_band",
        title="Average Delivery Time"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# 13. REFUND ANALYSIS
# =====================================================

st.header("07 | Refund Analysis")

st.info(
    "Refund analysis is pending connection to the "
    "original-order-linked refund dataset. "
    "No refund rate is estimated from delivered orders."
)

st.divider()

# =====================================================
# 14. EXPERIMENT ANALYSIS
# =====================================================

st.header("08 | Free Delivery Experiment")

experiment_data = filtered[
    filtered["experiment_group"].isin(
        ["control", "free_delivery"]
    )
]

experiment_summary = experiment_data.groupby(
    "experiment_group"
).agg(
    Night_Orders=(
        "time_band",
        lambda x: (x == "Night").sum()
    ),
    Average_GMV=("gmv", "mean"),
    Average_Contribution=(
        "contribution_before_store", "mean"
    )
).reset_index()

c1, c2 = st.columns(2)

with c1:

    fig = px.bar(
        experiment_summary,
        x="experiment_group",
        y="Night_Orders",
        color="experiment_group",
        title="Night Orders by Experiment Group"
    )

    st.plotly_chart(fig, use_container_width=True)

with c2:

    fig = px.bar(
        experiment_summary,
        x="experiment_group",
        y="Average_Contribution",
        color="experiment_group",
        title="Average Variable Contribution"
    )

    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    experiment_summary,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Order-level comparison among assigned customers. "
    "Assigned-user denominators and statistical tests "
    "are available in the experiment analysis."
)

st.divider()

# =====================================================
# 15. UNIT ECONOMICS
# =====================================================

st.header("09 | Unit Economics")

unit_data = filtered.groupby("time_band").agg(
    Orders=("order_id", "count"),
    GMV=("gmv", "sum"),
    Discounts=("discount", "sum"),
    Net_Revenue=("net_revenue", "sum"),
    Rider_Cost=("rider_cost_per_order", "sum")
).reset_index()

unit_data["Packaging Cost"] = (
    unit_data["Orders"] * 7
)

unit_data["Contribution Before Store"] = (
    unit_data["Net_Revenue"]
    - unit_data["Rider_Cost"]
    - unit_data["Packaging Cost"]
)

unit_data["Fixed Store Cost"] = 0

if "Night" in bands:

    unit_data.loc[
        unit_data["time_band"] == "Night",
        "Fixed Store Cost"
    ] = night_store_cost

unit_data["Final Contribution"] = (
    unit_data["Contribution Before Store"]
    - unit_data["Fixed Store Cost"]
)

unit_data["Margin / Order"] = (
    unit_data["Final Contribution"]
    / unit_data["Orders"]
)

st.dataframe(
    unit_data,
    use_container_width=True,
    hide_index=True
)

fig = px.bar(
    unit_data,
    x="time_band",
    y="Final Contribution",
    color="time_band",
    title="Final Contribution by Time Band"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================================
# 16. FOOTER
# =====================================================

st.markdown("""
<div style="text-align:center; padding:20px; color:#71809D;">
    <b>ZIPTTO | NIGHT OWL ANALYTICS</b><br>
    Executive Decision Support Dashboard | 2026
</div>
""", unsafe_allow_html=True)
