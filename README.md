# Inventory Optimization Engine

## Overview

A Python-based supply chain decision-support system
for demand forecasting, inventory optimization,
historical backtesting and multi-product analytics.

## Features

- Demand forecasting using moving averages
- Economic Order Quantity (EOQ)
- Safety stock calculations
- Reorder point optimization
- Supplier lead-time simulation
- Inventory holding and ordering cost analysis
- Stockout and fill-rate analysis
- Automated inventory policy optimization
- Historical backtesting
- Multi-product analytics
- Interactive Streamlit dashboard

## Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- Unittest

## Dataset

Walmart M5 Forecasting Accuracy dataset from Kaggle.

https://www.kaggle.com/competitions/m5-forecasting-accuracy

## Installation

    python3 -m pip install -r requirements.txt

## Execution

Download the dataset:

    python3 download_data.py

Prepare historical sales:

    python3 prepare_data.py

Run inventory optimization:

    python3 Inventory_Optimization_Engine.py

Run historical backtesting:

    python3 backtest.py

Run multi-product optimization:

    python3 multi_product.py

Launch the dashboard:

    python3 -m streamlit run dashboard.py

Run reliability tests:

    python3 -m unittest test_inventory -v

## Experimental Results

Backtest on Walmart M5 historical sales for one item over 389 test days,
comparing a fixed weekly ordering baseline with the optimized EOQ +
safety-stock + reorder-point policy.

| Metric        | Weekly Baseline | EOQ Policy |
|---------------|-----------------|------------|
| Fill rate     | 40.0%           | 97.5%      |
| Lost sales    | 168 units       | 7 units    |
| Orders placed | 56              | 6          |

Costs are modeled assumptions (see Limitations), so the comparison shows
policy behavior, not real dollar savings. The item has no sales for roughly
its first 900 days in the dataset.

Full output: `backtest_results.csv`

![Dashboard](dashboard.png)

## Limitations

Historical sales are used as a proxy for demand.
Inventory levels, ordering costs, holding costs and
supplier lead times are modeled assumptions.

Products are optimized independently without shared
warehouse capacity or purchasing budget constraints.

## Future Improvements

- Intermittent demand forecasting
- Supplier uncertainty modeling
- Multi-echelon inventory optimization
- Shared warehouse capacity optimization

## Author

Satvik Bandaru
Information Systems and Supply Chain Management
University of Arkansas

