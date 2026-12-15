import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load historical sales data
file_path = BASE_DIR / "data" / "sales_train_evaluation.csv"

sales = pd.read_csv(file_path)

# Identify historical daily sales columns
daily_columns = sorted(
    [col for col in sales.columns if col.startswith("d_")],
    key=lambda col: int(col.split("_")[1])
)

# Display available products
print("\nAVAILABLE PRODUCTS")
print(sales[["item_id", "store_id"]].head(20))

# Let the user select a product
item_id = input("\nEnter product ID: ")
store_id = input("Enter store ID: ")

selected = sales[
    (sales["item_id"] == item_id)
    & (sales["store_id"] == store_id)
]

if selected.empty:
    raise ValueError("Product or store not found.")

product = selected.iloc[0]

# Transform historical sales
dataset = pd.DataFrame({
    "day": range(1, len(daily_columns) + 1),
    "demand": product[daily_columns].astype(int).to_numpy()
})

# Validate data
if dataset["demand"].isna().any():
    raise ValueError("Missing demand values.")

if (dataset["demand"] < 0).any():
    raise ValueError("Negative demand detected.")

# Export the selected dataset
dataset.to_csv(
    BASE_DIR / "walmart_sales.csv",
    index=False
)

print("\nDATA PREPARATION COMPLETE")
print("=" * 40)
print(f"Product: {item_id}")
print(f"Store: {store_id}")
print(f"Historical days: {len(dataset)}")
print(f"Total sales: {dataset['demand'].sum()}")
print(f"Average daily sales: {dataset['demand'].mean():.2f}")
print(f"Standard deviation: {dataset['demand'].std():.2f}")

print("\nDataset preview:")
print(dataset.head(10))

print("\nSaved to walmart_sales.csv")
