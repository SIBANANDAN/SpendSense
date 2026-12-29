
import pandas as pd
from pathlib import Path

# Get the project folder location
project_folder = Path(__file__).resolve().parent.parent

# Load the expense dataset
file_path = project_folder / "data" / "expenses.csv"

df = pd.read_csv(file_path)

# Convert date column into date format
df["date"] = pd.to_datetime(df["date"])

# Display the dataset
print("\n===== SPENDSENSE EXPENSE DATA =====")
print(df)

# Calculate total income
total_income = df[df["type"] == "Income"]["amount"].sum()

# Calculate total expenses
total_expenses = df[df["type"] == "Expense"]["amount"].sum()

# Calculate remaining balance
balance = total_income - total_expenses

print("\n===== FINANCIAL SUMMARY =====")
print("Total Income: Rs.", total_income)
print("Total Expenses: Rs.", total_expenses)
print("Remaining Balance: Rs.", balance)

# Category-wise expense analysis
print("\n===== CATEGORY-WISE EXPENSES =====")

category_expenses = df[df["type"] == "Expense"].groupby("category")["amount"].sum()

print(category_expenses)

# Monthly expense analysis
print("\n===== MONTHLY EXPENSES =====")

df["month"] = df["date"].dt.strftime("%Y-%m")

monthly_expenses = df[df["type"] == "Expense"].groupby("month")["amount"].sum()

print(monthly_expenses)
