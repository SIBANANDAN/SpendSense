import pandas as pd
from pathlib import Path
from sklearn.linear_model import LinearRegression

project_folder = Path(__file__).resolve().parent.parent

file_path = project_folder / "data" / "expenses.csv"
df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"])

expenses = df[df["type"] == "Expense"].copy()

expenses["month"] = expenses["date"].dt.to_period("M")

monthly_expenses = expenses.groupby("month")["amount"].sum()

all_months = pd.period_range(
    monthly_expenses.index.min(),
    monthly_expenses.index.max(),
    freq="M"
)

monthly_expenses = monthly_expenses.reindex(
    all_months, fill_value=0
)

print("\n===== MONTHLY EXPENSE DATA =====")
print(monthly_expenses)

if len(monthly_expenses) < 2:
    print("Not enough monthly data for prediction.")

else:
    X = list(range(len(monthly_expenses)))
    y = monthly_expenses.values

    X = pd.DataFrame(X, columns=["Month_Number"])

    model = LinearRegression()
    model.fit(X, y)

    next_month = len(monthly_expenses)

    prediction = model.predict(
        pd.DataFrame([next_month], columns=["Month_Number"])
    )

    predicted_expense = max(0, prediction[0])

    next_month_name = (all_months[-1] + 1).strftime("%B %Y")

    print("\n===== EXPENSE PREDICTION =====")
    print("Predicted month:", next_month_name)
    print("Expected expenses: Rs.", round(predicted_expense, 2))

    print("\nModel trained successfully!")