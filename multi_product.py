import math
import pandas as pd
from pathlib import Path

from Inventory_Optimization_Engine import (
    simulate_inventory,
    LEAD_TIME,
    ORDER_COST,
    ANNUAL_HOLDING_COST
)

BASE_DIR = Path(__file__).resolve().parent

# Load Walmart dataset
sales = pd.read_csv(
    BASE_DIR / "data" / "sales_train_evaluation.csv"
)

daily_columns = sorted(
    [col for col in sales.columns if col.startswith("d_")],
    key=lambda col: int(col.split("_")[1])
)

# User selects store and products
print("AVAILABLE STORES")
print(sales["store_id"].unique())

store_id = input("Select store: ").strip()

store_data = sales[sales["store_id"] == store_id]

if store_data.empty:
    raise ValueError("Store not found.")

print("\nAVAILABLE PRODUCTS")
print(store_data["item_id"].head(30).to_string(index=False))

product_ids = input(
    "\nEnter product IDs separated by commas: "
).split(",")

product_ids = list(dict.fromkeys(
    item.strip() for item in product_ids
    if item.strip()
))

target = float(input("Target fill rate (%): "))

if not 0 < target <= 100:
    raise ValueError("Invalid fill rate.")

results = []

# Optimize each product independently
for item_id in product_ids:

    selected = store_data[
        store_data["item_id"] == item_id
    ]

    if selected.empty:
        print(f"Skipping unknown product: {item_id}")
        continue

    demand = selected.iloc[0][daily_columns].astype(int)

    # Chronological training and testing split
    split = int(len(demand) * 0.8)

    training = demand.iloc[:split]
    testing = demand.iloc[split:]

    average = training.mean()
    variability = training.std()

    if average <= 0:
        print(f"Skipping inactive product: {item_id}")
        continue

    # Analytical inventory calculations
    safety_stock = math.ceil(
        1.645 * variability * math.sqrt(LEAD_TIME)
    )

    reorder_point = math.ceil(
        average * LEAD_TIME + safety_stock
    )

    eoq = max(1, math.ceil(
        math.sqrt(
            2 * average * 365 * ORDER_COST
            / ANNUAL_HOLDING_COST
        )
    ))

    # Candidate inventory policies
    candidates = []

    for factor_r in [0.5, 0.75, 1, 1.25, 1.5, 2]:
        for factor_q in [0.5, 0.75, 1, 1.25, 1.5, 2]:

            point = max(0, math.ceil(
                reorder_point * factor_r
            ))

            quantity = max(1, math.ceil(
                eoq * factor_q
            ))

            performance = simulate_inventory(
                training.to_numpy(),
                point,
                quantity
            )

            if performance["Fill Rate"] >= target:
                candidates.append({
                    "point": point,
                    "quantity": quantity,
                    "cost": performance["Total Cost"]
                })

    if not candidates:
        print(f"No feasible training policy: {item_id}")
        continue

    best = min(candidates, key=lambda x: x["cost"])

    # Evaluate on unseen historical sales
    baseline = simulate_inventory(
        testing.to_numpy(),
        reorder_point,
        max(1, math.ceil(average * 7)),
        weekly_policy=True
    )

    optimized = simulate_inventory(
        testing.to_numpy(),
        best["point"],
        best["quantity"]
    )

    savings = (
        baseline["Total Cost"]
        - optimized["Total Cost"]
    )

    savings_percent = (
        savings / baseline["Total Cost"] * 100
        if baseline["Total Cost"] > 0
        else 0
    )

    results.append({
        "Product": item_id,
        "Store": store_id,
        "Average Daily Sales": average,
        "Safety Stock": safety_stock,
        "Reorder Point": best["point"],
        "Order Quantity": best["quantity"],
        "Baseline Cost": baseline["Total Cost"],
        "Optimized Cost": optimized["Total Cost"],
        "Baseline Fill Rate": baseline["Fill Rate"],
        "Optimized Fill Rate": optimized["Fill Rate"],
        "Lost Sales": optimized["Lost Sales"],
        "Cost Reduction (%)": savings_percent,
        "Service Target Met": optimized["Fill Rate"] >= target
    })

    print(f"Completed: {item_id}")

# Export results
if results:
    report = pd.DataFrame(results)

    print("\nMULTI-PRODUCT OPTIMIZATION RESULTS")
    print(report.round(2).to_string(index=False))

    report.to_csv(
        BASE_DIR / "multi_product_results.csv",
        index=False
    )

    print("\nResults saved successfully.")

else:
    print("No valid product results generated.")

