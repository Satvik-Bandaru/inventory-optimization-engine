import math
from pathlib import Path

import numpy as np
import pandas as pd

from Inventory_Optimization_Engine import (
    simulate_inventory,
    LEAD_TIME,
    ORDER_COST,
    ANNUAL_HOLDING_COST,
    SERVICE_FACTOR,
)

BASE_DIR = Path(__file__).resolve().parent


def main():

    # ==========================================
    # 1. LOAD HISTORICAL SALES DATA
    # ==========================================

    file_path = BASE_DIR / "walmart_sales.csv"

    if not file_path.is_file():
        raise FileNotFoundError(
            "Run prepare_data.py first to create walmart_sales.csv."
        )

    data = pd.read_csv(file_path)

    if not {"day", "demand"}.issubset(data.columns):
        raise ValueError(
            "Dataset must contain day and demand columns."
        )

    # Validate numerical data
    for column in ("day", "demand"):

        data[column] = pd.to_numeric(
            data[column], errors="raise"
        )

        values = data[column].to_numpy(dtype=float)

        if (
            not np.isfinite(values).all()
            or (values != np.floor(values)).any()
        ):
            raise ValueError(
                f"{column} must contain finite whole numbers."
            )

    data = data.sort_values("day").reset_index(drop=True)

    demand = data["demand"]

    if len(data) < 60 or (demand < 0).any():
        raise ValueError(
            "Need at least 60 days of nonnegative sales."
        )

    if not (data["day"].diff().dropna() == 1).all():
        raise ValueError(
            "Days must be consecutive and unique."
        )

    # ==========================================
    # 2. EXPERIMENT CONFIGURATION
    # ==========================================

    while True:

        try:

            train_ratio = float(
                input(
                    "Enter training proportion (e.g. 0.8): "
                )
            )

            if 0.5 <= train_ratio <= 0.9:
                break

        except ValueError:
            pass

        print(
            "Please enter a number between 0.5 and 0.9."
        )

    while True:

        try:

            initial_stock = int(
                input("Enter initial inventory units: ")
            )

            if initial_stock >= 0:
                break

        except ValueError:
            pass

        print("Please enter a nonnegative whole number.")

    # ==========================================
    # 3. TRAINING AND TESTING SPLIT
    # ==========================================

    split = int(len(data) * train_ratio)

    training = demand.iloc[:split]
    testing = demand.iloc[split:]

    average = training.mean()
    variability = training.std()

    if average <= 0:
        raise ValueError(
            "Select a product with positive training sales."
        )

    # ==========================================
    # 4. SAFETY STOCK
    # ==========================================

    safety_stock = math.ceil(
        SERVICE_FACTOR
        * variability
        * math.sqrt(LEAD_TIME)
    )

    # ==========================================
    # 5. REORDER POINT
    # ==========================================

    reorder_point = math.ceil(
        average * LEAD_TIME + safety_stock
    )

    # ==========================================
    # 6. ECONOMIC ORDER QUANTITY
    # ==========================================

    eoq = max(
        1,
        math.ceil(
            math.sqrt(
                2 * average * 365 * ORDER_COST
                / ANNUAL_HOLDING_COST
            )
        )
    )

    weekly_quantity = max(
        1,
        math.ceil(average * 7)
    )

    # ==========================================
    # 7. FORECAST ACCURACY
    # ==========================================

    forecast = demand.rolling(7).mean().shift(1)

    mae = (
        testing - forecast.iloc[split:]
    ).abs().mean()

    # ==========================================
    # 8. BASELINE INVENTORY SIMULATION
    # ==========================================

    baseline = simulate_inventory(
        testing.to_numpy(),
        reorder_point,
        weekly_quantity,
        weekly_policy=True,
        initial_stock=initial_stock
    )

    # ==========================================
    # 9. EOQ INVENTORY SIMULATION
    # ==========================================

    optimized = simulate_inventory(
        testing.to_numpy(),
        reorder_point,
        eoq,
        initial_stock=initial_stock
    )

    # ==========================================
    # 10. PERFORMANCE COMPARISON
    # ==========================================

    results = pd.DataFrame({
        "Weekly Baseline": baseline,
        "EOQ Policy": optimized
    })

    baseline_cost = baseline["Total Cost"]
    optimized_cost = optimized["Total Cost"]

    savings = baseline_cost - optimized_cost

    percentage = (
        100 * savings / baseline_cost
        if baseline_cost
        else float("nan")
    )

    # ==========================================
    # 11. DISPLAY RESULTS
    # ==========================================

    print("\nHISTORICAL BACKTEST")
    print("=" * 45)

    print(f"Training days: {len(training)}")
    print(f"Testing days: {len(testing)}")

    print(
        f"Training average daily sales: {average:.2f}"
    )

    print(f"Forecast MAE: {mae:.2f} units")
    print(f"Initial stock: {initial_stock} units")
    print(f"Safety stock: {safety_stock} units")
    print(f"Reorder point: {reorder_point} units")
    print(f"EOQ: {eoq} units")

    print("\nPOLICY COMPARISON")
    print(results.round(2))

    print("\nFINANCIAL PERFORMANCE")
    print(f"Baseline cost: ${baseline_cost:.2f}")
    print(f"EOQ policy cost: ${optimized_cost:.2f}")
    print(f"Modeled cost difference: ${savings:.2f}")
    print(f"Modeled cost reduction: {percentage:.2f}%")

    print(
        "\nHistorical sales are a demand proxy; "
        "inventory and costs are assumptions."
    )

    # ==========================================
    # 12. EXPORT EXPERIMENTAL RESULTS
    # ==========================================

    results.to_csv(
        BASE_DIR / "backtest_results.csv"
    )

    filename = (
        f"backtest_{train_ratio:g}"
        f"_stock_{initial_stock}.csv"
    )

    results.to_csv(BASE_DIR / filename)

    print("\nBACKTEST COMPLETE")
    print(f"Results saved to: {filename}")


if __name__ == "__main__":
    main()
