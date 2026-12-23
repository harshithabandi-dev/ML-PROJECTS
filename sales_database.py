
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Generate sample sales database
@st.cache_data
def load_data():
    np.random.seed(42)
    n = 500

    df = pd.DataFrame({
        "Order_ID": range(1001, 1001+n),
        "Date": pd.date_range("2025-01-01", periods=n),
        "Product": np.random.choice(
            ["Laptop", "Mobile", "Headphones",
             "Keyboard", "Mouse", "Monitor"], n
        ),
        "Category": np.random.choice(
            ["Electronics", "Accessories", "Computers"], n
        ),
        "Region": np.random.choice(
            ["North", "South", "East", "West"], n
        ),
        "Quantity": np.random.randint(1, 10, n),
        "Unit_Price": np.random.randint(500, 50000, n),
        "Customer": np.random.choice(
            ["Customer A", "Customer B", "Customer C",
             "Customer D", "Customer E"], n
        )
    })

    df["Sales"] = df["Quantity"] * df["Unit_Price"]
    df["Profit"] = df["Sales"] * np.random.uniform(0.08, 0.30, n)

    return df


df = load_data()

# Dashboard title
st.title("📊 Sales Database Analysis Dashboard")
st.write("Analyze business sales, revenue, profit and performance.")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=list(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=list(df["Category"].unique())
)

products = st.sidebar.multiselect(
    "Select Product",
    df["Product"].unique(),
    default=list(df["Product"].unique())
)

start_date = st.sidebar.date_input(
    "Start Date", df["Date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date", df["Date"].max().date()
)

# Filter data
filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Product"].isin(products)) &
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
]

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

# KPI calculations
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order_ID"].nunique()

average_order = (
    total_sales / total_orders if total_orders else 0
)

# Display KPI cards
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"₹{total_sales:,.0f}")
c2.metric("Total Profit", f"₹{total_profit:,.0f}")
c3.metric("Total Orders", total_orders)
c4.metric("Average Order Value", f"₹{average_order:,.0f}")

st.divider()

if filtered_df.empty:
    st.warning("No records found. Change your filters.")
else:

    # 1. Sales by region
    st.subheader("1. Sales by Region")

    region_data = filtered_df.groupby(
        "Region", as_index=False
    )["Sales"].sum()

    fig1 = px.bar(
        region_data,
        x="Region",
        y="Sales",
        color="Region",
        title="Revenue by Region",
        text_auto=".2s"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # 2. Category analysis
    st.subheader("2. Sales by Category")

    category_data = filtered_df.groupby(
        "Category", as_index=False
    )["Sales"].sum()

    fig2 = px.pie(
        category_data,
        names="Category",
        values="Sales",
        hole=0.4,
        title="Category-wise Sales"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # 3. Monthly sales
    st.subheader("3. Monthly Sales Trends")

    monthly_data = filtered_df.copy()
    monthly_data["Month"] = (
        monthly_data["Date"].dt.to_period("M").astype(str)
    )

    monthly = monthly_data.groupby(
        "Month", as_index=False
    )["Sales"].sum()

    fig3 = px.line(
        monthly,
        x="Month",
        y="Sales",
        markers=True,
        title="Monthly Revenue"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # 4. Top products
    st.subheader("4. Top 10 Selling Products")

    top_products = (
        filtered_df.groupby("Product")["Sales"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig4 = px.bar(
        top_products,
        x="Sales",
        y="Product",
        orientation="h",
        title="Product Performance"
    )

    st.plotly_chart(fig4, use_container_width=True)

    # 5. Sales records
    st.subheader("5. Sales Database Records")

    st.dataframe(filtered_df, use_container_width=True)

    # 6. Download CSV
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Sales Report",
        data=csv,
        file_name="sales_report.csv",
        mime="text/csv"
    )

    # 7. Business insights
    st.subheader("6. Business Insights")

    best_region = region_data.loc[
        region_data["Sales"].idxmax(), "Region"
    ]

    best_product = top_products.iloc[0]["Product"]

    st.success(f"Best performing region: {best_region}")
    st.info(f"Top revenue-generating product: {best_product}")

