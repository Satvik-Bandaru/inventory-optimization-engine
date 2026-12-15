from pathlib import Path
import math
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
LEAD_TIME = 7
INITIAL_STOCK = 300
ORDER_COST = 50.0
ANNUAL_HOLDING_COST = 4.0
STOCKOUT_PENALTY = 10.0
TARGET_FILL_RATE = 95.0
SERVICE_FACTOR = 1.645  # 95% target cycle service level (normal approximation)
HORIZON = 90


def simulate_inventory(daily_demand, reorder_point, order_quantity,
                       weekly_policy=False, initial_stock=INITIAL_STOCK):
    """Daily review, fixed lead time, lost sales, end-of-day holding costs."""
    if not isinstance(initial_stock, (int, np.integer)) or initial_stock < 0:
        raise ValueError("Initial inventory must be a nonnegative integer.")
    stock = initial_stock
    pending = {}
    fulfilled = lost = orders = 0
    holding_cost = 0.0
    for day, required in enumerate(daily_demand):
        required = int(required)
        stock += pending.pop(day, 0)
        position = stock + sum(pending.values())
        should_order = day % 7 == 0 if weekly_policy else position <= reorder_point
        if should_order:
            arrival = day + LEAD_TIME
            pending[arrival] = pending.get(arrival, 0) + order_quantity
            orders += 1
        sold = min(stock, required)
        stock -= sold
        fulfilled += sold
        lost += required - sold
        holding_cost += stock * ANNUAL_HOLDING_COST / 365
    ordering_cost = orders * ORDER_COST
    stockout_cost = lost * STOCKOUT_PENALTY
    total = fulfilled + lost
    return {
        "Total Cost": holding_cost + ordering_cost + stockout_cost,
        "Holding Cost": holding_cost,
        "Ordering Cost": ordering_cost,
        "Stockout Cost": stockout_cost,
        "Orders Placed": orders,
        "Lost Sales": lost,
        "Fill Rate": 100 * fulfilled / total if total else 100.0,
        "Ending Inventory": stock,
        "Ending On Order": sum(pending.values()),
    }


def evaluate(scenarios, point, quantity, weekly=False):
    return pd.DataFrame([simulate_inventory(s, point, quantity, weekly)
                         for s in scenarios])


def main():
    # 1. Load and validate data
    data = pd.read_csv(BASE_DIR / "sales.csv")
    if not {"day", "demand"}.issubset(data.columns):
        raise ValueError("sales.csv must contain day and demand columns")
    for col in ("day", "demand"):
        data[col] = pd.to_numeric(data[col], errors="raise")
        values = data[col].to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values != np.floor(values)).any():
            raise ValueError(f"{col} must contain finite whole numbers")
    data = data.sort_values("day").reset_index(drop=True)
    demand = data["demand"]
    if len(demand) < 15 or (demand < 0).any() or demand.sum() == 0:
        raise ValueError("Need at least 15 days of nonnegative demand, with some sales")
    if not (data["day"].diff().dropna() == 1).all():
        raise ValueError("Days must be consecutive and unique")

    # 2. Demand analysis and forecasting
    average = demand.mean()
    variability = demand.std()
    print("INVENTORY OPTIMIZATION ENGINE V1.2")
    print("\nDEMAND ANALYSIS")
    print(f"Total demand: {demand.sum():.0f}")
    print(f"Average daily demand: {average:.2f}")
    print(f"Minimum / maximum: {demand.min():.0f} / {demand.max():.0f}")
    print(f"Demand standard deviation: {variability:.2f}")
    print("\nDEMAND FORECASTING")
    for window in (3, 7, 14):
        print(f"{window}-day moving average: {demand.tail(window).mean():.2f}")
        data[f"forecast_{window}"] = demand.rolling(window).mean().shift(1)
    # Compare forecast errors over identical dates, using only prior demand.
    common = data.dropna(subset=["forecast_3", "forecast_7", "forecast_14"])
    print("\nFORECAST ACCURACY (MAE, common historical days)")
    for window in (3, 7, 14):
        mae = (common["demand"] - common[f"forecast_{window}"]).abs().mean()
        print(f"{window}-day MAE: {mae:.2f} units")