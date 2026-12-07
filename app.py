import os

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Retail Sales Dashboard", page_icon="📊", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "retail_sales_dataset.csv")


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df.dropna(subset=["Date", "Total Amount"])
    df["Year-Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    return df


if not os.path.exists(DATA_PATH):
    st.error(
        "Dataset not found. Put retail_sales_dataset.csv inside the data/ folder "
        "and run the app again."
    )
    st.stop()

df = load_data(DATA_PATH)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")

min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)

categories = sorted(df["Product Category"].dropna().unique())
selected_categories = st.sidebar.multiselect("Product category", categories, default=categories)

genders = sorted(df["Gender"].dropna().unique())
selected_genders = st.sidebar.multiselect("Gender", genders, default=genders)

min_age, max_age = int(df["Age"].min()), int(df["Age"].max())
age_range = st.sidebar.slider("Age range", min_age, max_age, (min_age, max_age))

# date_input returns a single date while the user is still picking the end date.
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:
    start, end = min_date, max_date

filtered = df[
    (df["Date"].dt.date >= start)
    & (df["Date"].dt.date <= end)
    & (df["Product Category"].isin(selected_categories))
    & (df["Gender"].isin(selected_genders))
    & (df["Age"].between(age_range[0], age_range[1]))
]

# Empty-state handling
if filtered.empty:
    st.warning("No sales match these filters. Try a wider date range or more categories, genders, or ages.")
    st.stop()

# ---------- Header ----------
st.title("Retail Sales Dashboard")
st.caption(f"{len(filtered):,} transactions from {start} to {end}")

# ---------- KPI cards ----------
overall_aov = df["Total Amount"].mean()
total_revenue = filtered["Total Amount"].sum()
total_units = filtered["Quantity"].sum()
avg_order = filtered["Total Amount"].mean()
unique_customers = filtered["Customer ID"].nunique()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Revenue", f"${total_revenue:,.0f}", f"{total_revenue / df['Total Amount'].sum() * 100:.1f}% of all sales")
k2.metric("Transactions", f"{len(filtered):,}")
k3.metric("Units Sold", f"{total_units:,}")
k4.metric("Avg Order Value", f"${avg_order:,.2f}", f"{avg_order - overall_aov:+,.2f} vs overall")
k5.metric("Unique Customers", f"{unique_customers:,}")

st.divider()

# ---------- Charts ----------
monthly = filtered.groupby("Year-Month", as_index=False)["Total Amount"].sum()
fig_trend = px.line(monthly, x="Year-Month", y="Total Amount", markers=True, title="Revenue Trend by Month")
st.plotly_chart(fig_trend, use_container_width=True)

by_category = filtered.groupby("Product Category", as_index=False)["Total Amount"].sum()
fig_cat = px.bar(
    by_category, x="Product Category", y="Total Amount", color="Product Category",
    title="Revenue by Product Category",
)

fig_scatter = px.scatter(
    filtered, x="Age", y="Total Amount", color="Gender", hover_data=["Product Category", "Quantity"],
    title="Order Value by Customer Age",
)

col_a, col_b = st.columns(2)
col_a.plotly_chart(fig_cat, use_container_width=True)
col_b.plotly_chart(fig_scatter, use_container_width=True)

# ---------- Automated insight ----------
if not by_category.empty and total_revenue > 0:
    top = by_category.sort_values("Total Amount", ascending=False).iloc[0]
    share = top["Total Amount"] / total_revenue * 100
    st.info(
        f"**Insight:** {top['Product Category']} is the top category, making up "
        f"{share:.1f}% of revenue in the selected period."
    )

# ---------- Filtered CSV download ----------
st.download_button(
    label="Download filtered data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_retail_sales.csv",
    mime="text/csv",
)
