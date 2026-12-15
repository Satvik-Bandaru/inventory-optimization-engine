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

Pending completion of historical experiments.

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

