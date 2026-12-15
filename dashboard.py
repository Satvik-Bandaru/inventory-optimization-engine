import streamlit as st
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Inventory Optimization Engine",
    page_icon="📦",
    layout="wide"
)

st.title("Inventory Optimization Engine")
st.caption("Supply Chain Analytics and Decision Support")

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.header("Navigation")

page = st.sidebar.radio(
    "Select module",
    [
        "Executive Overview",
        "Demand Forecasting",
        "Historical Backtesting",
        "Policy Optimization",
        "Multi-Product Analytics"
    ]
)

# ==========================================
# DATA LOADING
# ==========================================

def load_data(filename, **kwargs):
    path = BASE_DIR / filename

    if path.exists():
        return pd.read_csv(path, **kwargs)

    return None


# ==========================================
# EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.header("Executive Overview")

    data = load_data("walmart_sales.csv")

    if data is None:
        st.warning("Run prepare_data.py first.")

    else:
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Historical Days",
            len(data)
        )

        col2.metric(
            "Total Sales",
            int(data["demand"].sum())
        )

        col3.metric(
            "Average Daily Sales",
            round(data["demand"].mean(), 2)
        )

        col4.metric(
            "Demand Variability",
            round(data["demand"].std(), 2)
        )

        st.subheader("Historical Sales")

        st.line_chart(
            data.set_index("day")["demand"]
        )

        st.dataframe(data)

# ==========================================
# DEMAND FORECASTING
# ==========================================

elif page == "Demand Forecasting":

    st.header("Demand Forecasting")

    data = load_data("walmart_sales.csv")

    if data is None:
        st.warning("Prepare the dataset first.")

    else:

        data = data.sort_values("day")

        window = st.slider(
            "Moving average window",
            min_value=3,
            max_value=60,
            value=7
        )

        data["Forecast"] = (
            data["demand"]
            .rolling(window)
            .mean()
            .shift(1)
        )

        mae = (
            data["demand"] - data["Forecast"]
        ).abs().mean()

        next_forecast = data["demand"].tail(
            window
        ).mean()

        col1, col2 = st.columns(2)

        col1.metric(
            "Next Day Forecast",
            round(next_forecast, 2)
        )

        col2.metric(
            "Historical MAE",
            round(mae, 2)
        )

        st.line_chart(
            data.set_index("day")[
                ["demand", "Forecast"]
            ]
        )

        st.caption(
            "Historical one-day-ahead forecast errors. "
            "Use separate test data for final evaluation."
        )

# ==========================================
# HISTORICAL BACKTESTING
# ==========================================

elif page == "Historical Backtesting":

    st.header("Historical Backtesting")

    files = sorted(
        BASE_DIR.glob("backtest_*_stock_*.csv")
    )

    if files:

        selected = st.selectbox(
            "Select experiment",
            [file.name for file in files]
        )

    else:
        selected = "backtest_results.csv"

    results = load_data(
        selected,
        index_col=0
    )

    if results is None:
        st.warning("Run backtest.py first.")

    else:

        baseline = results.loc[
            "Total Cost", "Weekly Baseline"
        ]

        optimized = results.loc[
            "Total Cost", "EOQ Policy"
        ]

        reduction = (
            (baseline - optimized)
            / baseline * 100
            if baseline > 0 else None
        )

        fill_rate = results.loc[
            "Fill Rate", "EOQ Policy"
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "EOQ Policy Cost",
            f"${optimized:,.2f}"
        )

        col2.metric(
            "Cost Reduction",
            f"{reduction:.2f}%"
            if reduction is not None else "N/A"
        )

        col3.metric(
            "Fill Rate",
            f"{fill_rate:.2f}%"
        )

        st.subheader("Policy Cost Comparison")

        st.bar_chart(
            results.loc[
                ["Holding Cost",
                 "Ordering Cost",
                 "Stockout Cost"]
            ]
        )

        st.subheader("Full Experimental Results")

        st.dataframe(results.round(2))

# ==========================================
# POLICY OPTIMIZATION
# ==========================================

elif page == "Policy Optimization":

    st.header("Inventory Policy Optimization")

    st.info(
        "This section displays synthetic simulation "
        "results from the core engine."
    )

    results = load_data(
        "optimization_results.csv"
    )

    if results is None:

        st.warning(
            "Run Inventory_Optimization_Engine.py first."
        )

    else:

        target = st.slider(
            "Minimum average fill rate (%)",
            80.0,
            100.0,
            95.0
        )

        feasible = results[
            results["Average Fill Rate"] >= target
        ].sort_values("Average Cost")

        st.metric(
            "Feasible Policies",
            len(feasible)
        )

        if not feasible.empty:

            best = feasible.iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Reorder Point",
                int(best["Reorder Point"])
            )

            col2.metric(
                "Order Quantity",
                int(best["Order Quantity"])
            )

            col3.metric(
                "Average Tuning Cost",
                f"${best['Average Cost']:,.2f}"
            )

            st.subheader("Candidate Policies")

            st.scatter_chart(
                feasible,
                x="Average Cost",
                y="Average Fill Rate"
            )

            st.dataframe(feasible.round(2))

        else:
            st.warning(
                "No policies meet your service target."
            )

        validation = load_data(
            "simulation_results.csv"
        )

        if validation is not None:

            st.subheader(
                "Original Validation Results"
            )

            st.dataframe(validation.round(2))

# ==========================================
# MULTI-PRODUCT ANALYTICS
# ==========================================

elif page == "Multi-Product Analytics":

    st.header("Multi-Product Analytics")

    results = load_data(
        "multi_product_results.csv"
    )

    if results is None:

        st.warning(
            "Run multi_product.py first."
        )

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Products Analyzed",
            len(results)
        )

        col2.metric(
            "Total Modeled Cost",
            f"${results['Optimized Cost'].sum():,.2f}"
        )

        col3.metric(
            "Mean Product Fill Rate",
            f"{results['Optimized Fill Rate'].mean():.2f}%"
        )

        st.subheader("Product Cost Comparison")

        st.bar_chart(
            results.set_index("Product")[
                ["Baseline Cost", "Optimized Cost"]
            ]
        )

        st.subheader("Product Performance")

        st.dataframe(results.round(2))

        st.download_button(
            "Export Results",
            results.to_csv(index=False),
            "inventory_report.csv",
            "text/csv"
        )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Inventory Optimization Engine | "
    "Supply Chain Analytics Portfolio Project"
)

st.caption(
    "Historical sales are used as a demand proxy. "
    "Inventory levels, supplier lead times and costs "
    "are modeled assumptions, not verified Walmart "
    "operational data."
)
