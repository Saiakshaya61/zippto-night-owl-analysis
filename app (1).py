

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
# 2. PROFESSIONAL BLUE THEME
# =====================================================


st.markdown("""
<style>

/* Main page */
.stApp {
    background-color: #F4F7FC !important;
    color: #172B4D !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1, h2, h3, h4 {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* General text */
p, label, .stMarkdown {
    color: #344563;
}

/* Sidebar background and text */
[data-testid="stSidebar"] {
    background-color: #17365D !important;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Sidebar dropdown */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #B8C9DF !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] input {
    color: #17365D !important;
    -webkit-text-fill-color: #17365D !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] svg {
    fill: #17365D !important;
    color: #17365D !important;
}

/* Dropdown options */
[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="option"] {
    background-color: #FFFFFF !important;
    color: #17365D !important;
}

[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[data-baseweb="option"] * {
    color: #17365D !important;
    -webkit-text-fill-color: #17365D !important;
}

/* KPI cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE5F2 !important;
    border-radius: 14px !important;
    padding: 18px !important;
    box-shadow: 0 2px 8px rgba(23, 54, 93, 0.05);
}

[data-testid="stMetricLabel"] {
    color: #52657D !important;
    font-size: 14px;
}

[data-testid="stMetricValue"] {
    color: #17365D !important;
    font-weight: 700 !important;
}

/* Metric delta text visibility */
[data-testid="stMetricDelta"],
[data-testid="stMetricDelta"] *,
[data-testid="stMetricDelta"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Input text */
.stTextInput input {
    color: #17365D !important;
}

/* Tables */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border-radius: 10px;
}

/* Buttons */
.stButton button {
    background-color: #245B9E !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    color: #17365D !important;
    font-weight: 600;
}

/* Alerts */
[data-testid="stAlert"] {
    background-color: #17365D !important;
    border-radius: 10px;
}

[data-testid="stAlert"] *,
[data-testid="stAlert"] p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* Custom information box text */
.stMarkdown div[style*="background-color"],
.stMarkdown div[style*="background-color"] * {
    color: #17365D !important;
    -webkit-text-fill-color: #17365D !important;
}

/* Charts */
[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE5F2 !important;
    border-radius: 12px;
    padding: 8px;
}

/* Dividers */
hr {
    border-color: #DCE5F2 !important;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOAD DATA
# =====================================================

@st.cache_data
def load_data():

    orders = pd.read_csv("zippto_dashboard_data.csv.gz", compression="gzip")
    refunds = pd.read_csv("zippto_refunds_dashboard.csv")
    experiment = pd.read_csv("zippto_experiment_dashboard.csv")

    orders["created_at"] = pd.to_datetime(
        orders["created_at"], errors="coerce"
    )

    orders["date"] = orders["created_at"].dt.date

    refunds["original_order_time"] = pd.to_datetime(
        refunds["original_order_time"], errors="coerce"
    )

    for col in [
        "gmv", "discount", "delivery_fee",
        "net_revenue", "rider_cost_per_order",
        "contribution_before_store", "delivered_minutes"
    ]:
        if col in orders.columns:
            orders[col] = pd.to_numeric(
                orders[col], errors="coerce"
            )

    refunds["gmv"] = pd.to_numeric(
        refunds["gmv"], errors="coerce"
    )

    for col in [
        "night_orders", "night_gmv", "night_contribution"
    ]:
        experiment[col] = pd.to_numeric(
            experiment[col], errors="coerce"
        ).fillna(0)

    return orders, refunds, experiment


try:
    orders, refunds, experiment = load_data()

except Exception as error:
    st.error(f"Data loading error: {error}")
    st.stop()


# =====================================================
# 4. VALIDATE REQUIRED COLUMNS
# =====================================================

required_order_columns = [
    "order_id", "customer_id", "city", "created_at",
    "time_band", "hour", "gmv", "net_revenue",
    "contribution_before_store", "delivered_minutes",
    "on_time", "week"
]

missing_columns = [
    col for col in required_order_columns
    if col not in orders.columns
]

if missing_columns:
    st.error(f"Missing columns in order data: {missing_columns}")
    st.stop()


# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("🌙 ZIPPTO")
st.sidebar.caption("Night Owl Business Intelligence")

st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

city_options = ["All"] + sorted(
    orders["city"].dropna().unique().tolist()
)

city = st.sidebar.selectbox(
    "Select City",
    city_options
)

time_options = ["All", "Day", "Night"]

time_band = st.sidebar.selectbox(
    "Select Time Band",
    time_options
)

week_options = ["All"] + sorted(
    orders["week"].dropna().unique().tolist()
)

week = st.sidebar.selectbox(
    "Select Week",
    week_options
)

group_options = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

experiment_group = st.sidebar.selectbox(
    "Experiment Group",
    group_options
)

st.sidebar.divider()

st.sidebar.caption(
    "Data period: 28 September – 22 November 2026"
)

# =====================================================
# 6. APPLY FILTERS
# =====================================================

base_df = orders.copy()

if city != "All":
    base_df = base_df[base_df["city"] == city]

if week != "All":
    base_df = base_df[base_df["week"] == week]

if experiment_group != "All":
    base_df = base_df[
        base_df["experiment_group"] == experiment_group
    ]

df = base_df.copy()

if time_band != "All":
    df = df[df["time_band"] == time_band]

night_orders = df[df["time_band"] == "Night"].copy()
day_orders = df[df["time_band"] == "Day"].copy()


# =====================================================
# 7. HEADER
# =====================================================

st.title("🌙 Zippto Night Owl Analytics")

st.subheader(
    "Are late-night orders making or losing money?"
)

st.caption(
    "Business Performance  |  Customer Behaviour  |  "
    "Delivery Operations  |  Refunds  |  Experiment Analysis"
)

st.divider()


# =====================================================
# 8. EXECUTIVE OVERVIEW
# =====================================================

st.header("01 | Executive Overview")

total_orders = len(df)
total_gmv = df["gmv"].sum()
total_revenue = df["net_revenue"].sum()
total_contribution = df["contribution_before_store"].sum()

total_customers = df["customer_id"].nunique()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Delivered Orders", f"{total_orders:,}")
k2.metric("Gross Merchandise Value", f"₹{total_gmv:,.0f}")
k3.metric("Net Revenue", f"₹{total_revenue:,.0f}")
k4.metric(
    "Contribution Before Store Cost",
    f"₹{total_contribution:,.0f}"
)

k5, k6, k7, k8 = st.columns(4)

k5.metric("Unique Customers", f"{total_customers:,}")

k6.metric(
    "Night Orders",
    f"{len(night_orders):,}"
)

night_share = (
    len(night_orders) / total_orders * 100
    if total_orders else 0
)

k7.metric("Night Order Share", f"{night_share:.2f}%")

k8.metric(
    "Average Order Value",
    f"₹{df['gmv'].mean():,.2f}" if total_orders else "₹0"
)

st.markdown(
    '''
    <div style="background-color:#E5F0FF;
                color:#17365D;
                padding:18px;
                border-radius:10px;
                border:1px solid #B8D2F5;
                font-size:15px;
                font-weight:600;">
        Experiment metrics use all assigned users, including users with zero night orders.
        City filter applies; week and time-band filters do not.
    </div>
    ''',
    unsafe_allow_html=True
)

st.divider()


# =====================================================
# 9. CITY PERFORMANCE
# =====================================================

st.header("02 | City Performance")

city_summary = (
    df.groupby("city")
    .agg(
        orders=("order_id", "count"),
        customers=("customer_id", "nunique"),
        gmv=("gmv", "sum"),
        revenue=("net_revenue", "sum"),
        contribution=("contribution_before_store", "sum")
    )
    .reset_index()
)

city_summary["AOV"] = (
    city_summary["gmv"] / city_summary["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        city_summary,
        x="city",
        y="gmv",
        color="city",
        title="GMV by City",
        text_auto=".2s",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        city_summary,
        x="city",
        y="orders",
        color="city",
        title="Orders by City",
        text_auto=True,
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

st.subheader("City Performance Table")

st.dataframe(
    city_summary.style.format({
        "gmv": "₹{:,.2f}",
        "revenue": "₹{:,.2f}",
        "contribution": "₹{:,.2f}",
        "AOV": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =====================================================
# 10. DAY VS NIGHT ANALYSIS
# =====================================================

st.header("03 | Day vs Night Analysis")

day_night = (
    df.groupby("time_band")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        revenue=("net_revenue", "sum"),
        contribution=("contribution_before_store", "sum"),
        avg_delivery_time=("delivered_minutes", "mean")
    )
    .reset_index()
)

day_night["AOV"] = (
    day_night["gmv"] / day_night["orders"]
)

day_night["contribution_per_order"] = (
    day_night["contribution"] / day_night["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        day_night,
        x="time_band",
        y="orders",
        color="time_band",
        title="Day vs Night Orders",
        text_auto=True,
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        day_night,
        x="time_band",
        y="AOV",
        color="time_band",
        title="Average Order Value",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    day_night.style.format({
        "gmv": "₹{:,.2f}",
        "revenue": "₹{:,.2f}",
        "contribution": "₹{:,.2f}",
        "AOV": "₹{:,.2f}",
        "contribution_per_order": "₹{:,.2f}",
        "avg_delivery_time": "{:.2f} min"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =====================================================
# 11. HOURLY DEMAND TRENDS
# =====================================================

st.header("04 | Hourly Demand Trends")

hourly = (
    df.groupby("hour")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        contribution=("contribution_before_store", "sum")
    )
    .reset_index()
    .sort_values("hour")
)

fig = px.line(
    hourly,
    x="hour",
    y="orders",
    markers=True,
    title="Order Volume Across 24 Hours",
    template="plotly_white"
)

fig.update_traces(
    line=dict(width=3),
    marker=dict(size=8)
)

fig.update_layout(
    xaxis_title="Hour of Day",
    yaxis_title="Number of Orders",
    xaxis=dict(dtick=1)
)

st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

if not hourly.empty:

    peak_hour = hourly.loc[
        hourly["orders"].idxmax()
    ]

    lowest_hour = hourly.loc[
        hourly["orders"].idxmin()
    ]

    col1.metric(
        "Highest Demand Hour",
        f"{int(peak_hour['hour']):02d}:00",
        f"{int(peak_hour['orders']):,} orders"
    )

    col2.metric(
        "Lowest Demand Hour",
        f"{int(lowest_hour['hour']):02d}:00",
        f"{int(lowest_hour['orders']):,} orders"
    )

st.divider()


# =====================================================
# 12. CUSTOMER BEHAVIOUR
# =====================================================

st.header("05 | Customer Behaviour")

customer_summary = (
    df.groupby("customer_id")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

unique_customers = len(customer_summary)

repeat_customers = customer_summary[
    customer_summary["orders"] >= 2
]

repeat_rate = (
    len(repeat_customers) / unique_customers * 100
    if unique_customers else 0
)

night_customer_counts = (
    night_orders.groupby("customer_id")
    .size()
)

night_unique = len(night_customer_counts)

night_repeat_count = (
    night_customer_counts >= 2
).sum()

night_repeat_rate = (
    night_repeat_count / night_unique * 100
    if night_unique else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Unique Customers", f"{unique_customers:,}")

c2.metric(
    "Repeat Customers",
    f"{len(repeat_customers):,}"
)

c3.metric("Overall Repeat Rate", f"{repeat_rate:.2f}%")

c4.metric(
    "Night Repeat Rate",
    f"{night_repeat_rate:.2f}%"
)

st.caption(
    "Repeat rate = customers with 2 or more orders divided by "
    "customers with at least one order in the selected data."
)

if not customer_summary.empty:

    customer_distribution = (
        customer_summary["orders"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    customer_distribution.columns = [
        "orders_per_customer",
        "customers"
    ]

    fig = px.bar(
        customer_distribution,
        x="orders_per_customer",
        y="customers",
        title="Customer Order Frequency",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =====================================================
# 13. DELIVERY PERFORMANCE
# =====================================================

st.header("06 | Delivery Performance")

delivery = (
    df.groupby("time_band")
    .agg(
        orders=("order_id", "count"),
        avg_delivery_minutes=("delivered_minutes", "mean"),
        on_time_rate=("on_time", "mean")
    )
    .reset_index()
)

delivery["on_time_rate"] *= 100

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        delivery,
        x="time_band",
        y="avg_delivery_minutes",
        color="time_band",
        title="Average Delivery Time",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        delivery,
        x="time_band",
        y="on_time_rate",
        color="time_band",
        title="On-Time Delivery Rate",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(
        showlegend=False,
        yaxis_title="On-Time Delivery (%)"
    )

    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    delivery.style.format({
        "avg_delivery_minutes": "{:.2f}",
        "on_time_rate": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =====================================================
# 14. REFUND ANALYSIS
# =====================================================

st.header("07 | Refund Analysis")

refund_df = refunds.copy()

refund_df = refund_df.dropna(
    subset=["original_order_time"]
)

if city != "All":
    refund_df = refund_df[
        refund_df["original_city"] == city
    ]

if week != "All":
    refund_df["refund_week"] = (
        refund_df["original_order_time"]
        .dt.strftime("%Y-W%W")
    )

    refund_df = refund_df[
        refund_df["refund_week"] == week
    ]

if time_band != "All":
    refund_df = refund_df[
        refund_df["time_band"] == time_band
    ]

refund_df["refund_amount"] = refund_df["gmv"].abs()

refund_summary = (
    refund_df.groupby("time_band")
    .agg(
        refund_count=("order_id", "count"),
        refund_gmv=("refund_amount", "sum")
    )
    .reset_index()
)

refund_denominator = (
    base_df.groupby("time_band")["gmv"]
    .sum()
    .to_dict()
)

refund_summary["delivered_gmv"] = (
    refund_summary["time_band"]
    .map(refund_denominator)
    .fillna(0)
)

refund_summary["refund_rate"] = (
    refund_summary["refund_gmv"] /
    refund_summary["delivered_gmv"].replace(0, pd.NA) * 100
)

if not refund_summary.empty:

    r1, r2, r3 = st.columns(3)

    r1.metric(
        "Refund Records",
        f"{len(refund_df):,}"
    )

    r2.metric(
        "Refunded GMV",
        f"₹{refund_df['refund_amount'].sum():,.2f}"
    )

    overall_delivered_gmv = base_df["gmv"].sum()

    overall_refund_rate = (
        refund_df["refund_amount"].sum() /
        overall_delivered_gmv * 100
        if overall_delivered_gmv else 0
    )

    r3.metric(
        "Overall Refund Rate",
        f"{overall_refund_rate:.2f}%"
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            refund_summary,
            x="time_band",
            y="refund_count",
            color="time_band",
            title="Refund Count by Original Order Time",
            text_auto=True,
            template="plotly_white"
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.bar(
            refund_summary,
            x="time_band",
            y="refund_rate",
            color="time_band",
            title="Refund Rate by Original Order Time",
            text_auto=".2f",
            template="plotly_white"
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="Refund Rate (%)"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        refund_summary.style.format({
            "refund_gmv": "₹{:,.2f}",
            "delivered_gmv": "₹{:,.2f}",
            "refund_rate": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No matching refund records for the selected filters.")

st.caption(
    "Refunds are grouped by the original order's city, week and time band. "
    "Refund rate uses delivered GMV for the same selected cohort."
)

st.divider()


# =====================================================
# 15. FREE DELIVERY EXPERIMENT
# =====================================================

st.header("08 | Free Delivery Experiment")

st.markdown(
    "Comparison of control users and users assigned free delivery."
)

exp = experiment.copy()

if city != "All":
    exp = exp[exp["city"] == city]

# Both experiment groups are kept for a fair comparison.
# Week and time-band filters do not apply to the user-level
# experiment dataset, which contains full launch-period metrics.

exp_summary = (
    exp.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        night_orders=("night_orders", "sum"),
        night_gmv=("night_gmv", "sum"),
        night_contribution=("night_contribution", "sum")
    )
    .reset_index()
)

exp_summary["users_with_night_orders"] = (
    exp.groupby("experiment_group")["night_orders"]
    .apply(lambda x: (x > 0).sum())
    .reindex(exp_summary["experiment_group"])
    .values
)

exp_summary["conversion_rate"] = (
    exp_summary["users_with_night_orders"] /
    exp_summary["assigned_users"] * 100
)

exp_summary["orders_per_user"] = (
    exp_summary["night_orders"] /
    exp_summary["assigned_users"]
)

exp_summary["AOV"] = (
    exp_summary["night_gmv"] /
    exp_summary["night_orders"].replace(0, pd.NA)
)

exp_summary["contribution_per_user"] = (
    exp_summary["night_contribution"] /
    exp_summary["assigned_users"]
)

st.dataframe(
    exp_summary.style.format({
        "night_gmv": "₹{:,.2f}",
        "night_contribution": "₹{:,.2f}",
        "conversion_rate": "{:.2f}%",
        "orders_per_user": "{:.3f}",
        "AOV": "₹{:,.2f}",
        "contribution_per_user": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        exp_summary,
        x="experiment_group",
        y="orders_per_user",
        color="experiment_group",
        title="Night Orders per Assigned User",
        text_auto=".3f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        exp_summary,
        x="experiment_group",
        y="contribution_per_user",
        color="experiment_group",
        title="Night Contribution per Assigned User",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(
        showlegend=False,
        yaxis_title="Contribution per User (₹)"
    )

    st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        exp_summary,
        x="experiment_group",
        y="conversion_rate",
        color="experiment_group",
        title="Night Order Conversion Rate",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        exp_summary,
        x="experiment_group",
        y="AOV",
        color="experiment_group",
        title="Night Average Order Value",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

st.info(
    "Experiment metrics use all assigned users, including users with zero "
    "night orders. City filter applies; week and time-band filters do not."
)

st.divider()


# =====================================================
# 16. UNIT ECONOMICS
# =====================================================

st.header("09 | Unit Economics")

# Unit economics uses all assigned customer orders
# in selected city/week, not only one experiment group.
# Fixed store costs are business costs and must not be
# reduced based on experiment-group selection.

econ_df = orders.copy()

if city != "All":
    econ_df = econ_df[econ_df["city"] == city]

if week != "All":
    econ_df = econ_df[econ_df["week"] == week]

unit = (
    econ_df.groupby("time_band")
    .agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        variable_contribution=("contribution_before_store", "sum")
    )
    .reset_index()
)

unit["contribution_per_order_before_store"] = (
    unit["variable_contribution"] /
    unit["orders"].replace(0, pd.NA)
)

# Count actual calendar dates in the selected week.
calendar = pd.DataFrame({
    "date": pd.date_range(
        start="2026-09-28",
        end="2026-11-22",
        freq="D"
    )
})

calendar["week"] = calendar["date"].dt.strftime("%Y-W%W")

if week != "All":
    calendar = calendar[calendar["week"] == week]

selected_dates = len(calendar)

selected_city_count = (
    orders["city"].nunique()
    if city == "All"
    else 1
)

night_fixed_cost = (
    selected_city_count * 4 * selected_dates * 2300
)

night_row = unit[
    unit["time_band"] == "Night"
]

if not night_row.empty:

    night_count = int(night_row.iloc[0]["orders"])

    night_variable = float(
        night_row.iloc[0]["variable_contribution"]
    )

else:

    night_count = 0
    night_variable = 0

night_final = night_variable - night_fixed_cost

night_final_per_order = (
    night_final / night_count
    if night_count else 0
)

u1, u2, u3, u4 = st.columns(4)

u1.metric(
    "Night Orders",
    f"{night_count:,}"
)

u2.metric(
    "Variable Contribution",
    f"₹{night_variable:,.2f}"
)

u3.metric(
    "Fixed Night Store Cost",
    f"₹{night_fixed_cost:,.2f}"
)

u4.metric(
    "Final Night Contribution",
    f"₹{night_final:,.2f}"
)

st.metric(
    "Final Night Contribution per Order",
    f"₹{night_final_per_order:,.2f}"
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        unit,
        x="time_band",
        y="contribution_per_order_before_store",
        color="time_band",
        title="Contribution per Order Before Fixed Cost",
        text_auto=".2f",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

with col2:

    fig = px.bar(
        unit,
        x="time_band",
        y="variable_contribution",
        color="time_band",
        title="Total Variable Contribution",
        text_auto=".2s",
        template="plotly_white"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

st.subheader("City-wise Night Unit Economics")

city_night = (
    econ_df[econ_df["time_band"] == "Night"]
    .groupby("city")
    .agg(
        night_orders=("order_id", "count"),
        variable_contribution=(
            "contribution_before_store", "sum"
        )
    )
    .reset_index()
)

city_night["fixed_store_cost"] = (
    4 * selected_dates * 2300
)

city_night["final_contribution"] = (
    city_night["variable_contribution"] -
    city_night["fixed_store_cost"]
)

city_night["final_margin_per_order"] = (
    city_night["final_contribution"] /
    city_night["night_orders"].replace(0, pd.NA)
)

st.dataframe(
    city_night.style.format({
        "variable_contribution": "₹{:,.2f}",
        "fixed_store_cost": "₹{:,.2f}",
        "final_contribution": "₹{:,.2f}",
        "final_margin_per_order": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.warning(
    "Fixed cost = 4 night-enabled stores per city × selected calendar "
    "days × ₹2,300 per store-night. Unit economics ignores the "
    "experiment-group filter because fixed store costs are business-wide."
)

st.divider()


# =====================================================
# 17. DATA QUALITY AND METHODOLOGY
# =====================================================

st.header("10 | Data Quality & Methodology")

q1, q2, q3, q4 = st.columns(4)

q1.metric("Dashboard Order Rows", f"{len(orders):,}")

q2.metric(
    "Unique Order IDs",
    f"{orders['order_id'].nunique():,}"
)

q3.metric(
    "Refund Rows",
    f"{len(refunds):,}"
)

q4.metric(
    "Experiment Users",
    f"{experiment['customer_id'].nunique():,}"
)

st.subheader("Missing Values in Dashboard Orders")

missing = (
    orders.isnull()
    .sum()
    .reset_index()
)

missing.columns = ["Column", "Missing Values"]

missing = missing[missing["Missing Values"] > 0]

if missing.empty:
    st.success("No missing values in the dashboard order dataset.")
else:
    st.dataframe(
        missing,
        use_container_width=True,
        hide_index=True
    )

st.subheader("Business Definitions")

definitions = pd.DataFrame({
    "Metric": [
        "Night Order",
        "Day Order",
        "Net Revenue",
        "Variable Contribution",
        "Final Night Contribution",
        "Refund Rate",
        "Repeat Customer"
    ],
    "Definition": [
        "Order placed between 00:00 and 04:00 IST.",
        "Order placed outside the night window.",
        "22% × (GMV - Discount) + Delivery Fee.",
        "Net Revenue - Rider Cost - Packaging Cost.",
        "Night Variable Contribution - Fixed Night Store Cost.",
        "Refunded GMV / Delivered GMV × 100.",
        "Customer with at least two orders in the selected cohort."
    ]
})

st.dataframe(
    definitions,
    use_container_width=True,
    hide_index=True
)

st.subheader("Dashboard Filter Notes")

st.markdown("""
- City and week filters apply to the main operational analysis.
- Time-band filter applies to order-level sections.
- Experiment analysis compares both assigned groups and uses the
  assigned-user dataset.
- Unit economics includes all orders in the selected city and week.
- Fixed night-store costs are not reduced for experiment-group filters.
- Refunds are matched using the original order ID and original order time.
""")

# =====================================================
# 18. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px; color:#52657D;">
    <h3 style="color:#17365D;">🌙 ZIPPTO NIGHT OWL ANALYTICS</h3>
    <p>India AI Open 2026 | Data Analyst – Gen AI</p>
    <p>Business Intelligence • Data Analytics • Unit Economics</p>
    <p>Analysis Period: 28 September – 22 November 2026</p>
</div>
""", unsafe_allow_html=True)
