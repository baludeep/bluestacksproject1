import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Mutual Fund Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# Load Data
# -----------------------------

@st.cache_data
def load_data():

    master = pd.read_csv(
        "data/processed/master_dataset.csv"
    )

    nav = pd.read_csv(
        "data/raw/02_nav_history.csv"
    )

    aum = pd.read_csv(
        "data/raw/03_aum_by_fund_house.csv"
    )

    return master, nav, aum

master, nav, aum = load_data()

# -----------------------------
# Sidebar
# -----------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose Section",
    [
        "Overview",
        "Fund Performance",
        "NAV Explorer",
        "Investor Analytics",
        "Portfolio Analytics",
        "Industry Analytics"
    ]
)

# ==========================================================
# OVERVIEW
# ==========================================================

if page == "Overview":

    st.title("📊 Mutual Fund Analytics Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Schemes",
            len(master)
        )

    with col2:
        st.metric(
            "Fund Houses",
            master["fund_house_perf"].nunique()
        )

    with col3:
        st.metric(
            "Avg 5Y Return",
            f"{master['return_5yr_pct'].mean():.2f}%"
        )

    with col4:
        st.metric(
            "Highest Return",
            f"{master['return_5yr_pct'].max():.2f}%"
        )

    st.subheader("Fund Category Distribution")

    cat = (
        master["category_perf"]
        .value_counts()
        .reset_index()
    )

    cat.columns = ["Category", "Count"]

    fig = px.pie(
        cat,
        names="Category",
        values="Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================================
# FUND PERFORMANCE
# ==========================================================

elif page == "Fund Performance":

    st.title("📈 Fund Performance Analysis")

    top10 = (
        master
        .sort_values(
            "return_5yr_pct",
            ascending=False
        )
        .head(10)
    )

    fig = px.bar(
        top10,
        x="return_5yr_pct",
        y="scheme_name_perf",
        orientation="h",
        title="Top 10 Funds by 5-Year Return"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Alpha vs Sharpe Ratio")

    fig2 = px.scatter(
        master,
        x="alpha",
        y="sharpe_ratio",
        color="category_perf",
        hover_name="scheme_name_perf"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    st.subheader("Performance Table")

    st.dataframe(
        master[
            [
                "scheme_name_perf",
                "return_1yr_pct",
                "return_3yr_pct",
                "return_5yr_pct",
                "alpha",
                "sharpe_ratio"
            ]
        ],
        use_container_width=True
    )

# ==========================================================
# NAV EXPLORER
# ==========================================================

elif page == "NAV Explorer":

    st.title("📉 NAV Trend Explorer")

    scheme_map = (
        master[
            [
                "amfi_code",
                "scheme_name_perf"
            ]
        ]
        .drop_duplicates()
    )

    selected_scheme = st.selectbox(
        "Select Fund",
        scheme_map["scheme_name_perf"]
    )

    selected_code = (
        scheme_map[
            scheme_map["scheme_name_perf"]
            == selected_scheme
        ]["amfi_code"]
        .iloc[0]
    )

    nav_fund = nav[
        nav["amfi_code"]
        == selected_code
    ].copy()

    nav_fund["date"] = pd.to_datetime(
        nav_fund["date"]
    )

    fig = px.line(
        nav_fund,
        x="date",
        y="nav",
        title=selected_scheme
    )
    col1, col2, col3 = st.columns(3)

    col1.metric("Latest NAV", f"₹{nav_fund['nav'].iloc[-1]:.2f}")
    col2.metric("Highest NAV", f"₹{nav_fund['nav'].max():.2f}")
    col3.metric("Lowest NAV", f"₹{nav_fund['nav'].min():.2f}")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        nav_fund.tail(),
        use_container_width=True
    )

# ==========================================================
# INVESTOR ANALYTICS
# ==========================================================

elif page == "Investor Analytics":

    st.title("👥 Investor Analytics")

    st.subheader("Risk vs Return Distribution")

    fig = px.scatter(
        master,
        x="std_dev_ann_pct",
        y="return_5yr_pct",
        color="risk_category",
        size="aum_crore",
        hover_name="scheme_name_perf",
        title="Risk vs Return (bubble size = AUM)"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Fund Category by Risk Level")

    risk_dist = master["risk_category"].value_counts().reset_index()
    risk_dist.columns = ["Risk Category", "Count"]

    fig_risk = px.bar(
        risk_dist,
        x="Risk Category",
        y="Count",
        color="Risk Category"
    )

    st.plotly_chart(fig_risk, use_container_width=True)

# ==========================================================
# PORTFOLIO ANALYTICS
# ==========================================================

elif page == "Portfolio Analytics":

    st.title("💼 Portfolio Analytics")

    st.subheader("Top Fund Houses by AUM")

    fund_house_aum = (
        master
        .groupby("fund_house_perf")["aum_crore"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig = px.bar(
        fund_house_aum,
        x="fund_house_perf",
        y="aum_crore",
        title="Top 10 Fund Houses by AUM (Cr)"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Expense Ratio Analysis")

    fig_expense = px.box(
        master,
        x="category_perf",
        y="expense_ratio_pct_fund",
        color="category_perf",
        title="Expense Ratio by Category"
    )

    st.plotly_chart(fig_expense, use_container_width=True)

# ==========================================================
# INDUSTRY ANALYTICS
# ==========================================================

elif page == "Industry Analytics":

    st.title("📊 Industry Analytics")

    st.subheader("Scheme Count by Category")

    category_dist = (
        master["category_fund"]
        .value_counts()
        .reset_index()
    )
    category_dist.columns = ["Category", "Count"]

    fig = px.pie(
        category_dist,
        names="Category",
        values="Count"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Average Metrics by Category")

    avg_metrics = (
        master
        .groupby("category_fund")
        [["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "sharpe_ratio"]]
        .mean()
        .reset_index()
    )

    st.dataframe(avg_metrics, use_container_width=True)