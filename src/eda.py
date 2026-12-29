
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
project_folder = Path(__file__).resolve().parent.parent
file_path = project_folder / "data" / "expenses.csv"
df = pd.read_csv(file_path)
expenses = df[df["type"] == "Expense"].copy()
output_folder = project_folder / "screenshots"
output_folder.mkdir(exist_ok=True)
sns.set_style("whitegrid")
category_expenses = expenses.groupby("category")["amount"].sum()
print("\n===== CATEGORY-WISE EXPENSES =====")
print(category_expenses)

print("\nHighest spending category:",
      category_expenses.idxmax())

plt.figure(figsize=(9, 5))
category_expenses.sort_values().plot(
    kind="bar",
    title="Category-wise Expenses"
)
plt.xlabel("Category")
plt.ylabel("Amount (Rs.)")
plt.tight_layout()
plt.savefig(output_folder / "category_expenses.png")
plt.show()


# 2. Monthly expense analysis
expenses["date"] = pd.to_datetime(expenses["date"])
expenses["month"] = expenses["date"].dt.strftime("%B")

monthly_expenses = expenses.groupby("month")["amount"].sum()

print("\n===== MONTHLY EXPENSES =====")
print(monthly_expenses)

plt.figure(figsize=(8, 5))
monthly_expenses.plot(
    kind="line",
    marker="o",
    title="Monthly Expense Trend"
)
plt.xlabel("Month")
plt.ylabel("Amount (Rs.)")
plt.tight_layout()
plt.savefig(output_folder / "monthly_expenses.png")
plt.show()


# 3. Payment method analysis
payment_expenses = expenses.groupby("payment_method")["amount"].sum()

print("\n===== PAYMENT METHOD ANALYSIS =====")
print(payment_expenses)

plt.figure(figsize=(7, 7))
plt.pie(
    payment_expenses,
    labels=payment_expenses.index,
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Expenses by Payment Method")
plt.tight_layout()
plt.savefig(output_folder / "payment_methods.png")
plt.show()

print("\nAll graphs created successfully!")
