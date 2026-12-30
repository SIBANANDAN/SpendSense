
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="SpendSense | Smart Spending Intelligence",
    page_icon="💰",
    layout="wide"
)

# Project folder
project_folder = Path(__file__).resolve().parent

# Load dataset
file_path = project_folder / "data" / "expenses.csv"
df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"])

# Dashboard title
st.title("💰 SpendSense")
st.subheader("Smart Spending Intelligence")
st.write("Understand your spending. Manage your money better.")

st.divider()

# Sidebar filters
st.sidebar.title("Dashboard Filters")

categories = sorted(df[df["type"] == "Expense"]["category"].unique())

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    categories,
    default=categories
)

payment_methods = sorted(df["payment_method"].unique())

selected_payment = st.sidebar.multiselect(
    "Payment Method",
    payment_methods,
    default=payment_methods
)

selected_type = st.sidebar.selectbox(
    "Transaction Type",
    ["All", "Income", "Expense"]
)

# Filter dataset
filtered_df = df[
    (df["payment_method"].isin(selected_payment))
]

if selected_type != "All":
    filtered_df = filtered_df[
        filtered_df["type"] == selected_type
    ]

if selected_type == "Expense":
    filtered_df = filtered_df[
        filtered_df["category"].isin(selected_categories)
    ]

elif selected_type == "All":
    filtered_df = filtered_df[
        (filtered_df["type"] == "Income") |
        (filtered_df["category"].isin(selected_categories))
    ]

# Calculate financial summary
total_income = filtered_df[
    filtered_df["type"] == "Income"
]["amount"].sum()

total_expenses = filtered_df[
    filtered_df["type"] == "Expense"
]["amount"].sum()

balance = total_income - total_expenses

# Financial summary cards
st.header("Financial Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Income",
    f"₹{total_income:,.0f}"
)

col2.metric(
    "Total Expenses",
    f"₹{total_expenses:,.0f}"
)

col3.metric(
    "Remaining Balance",
    f"₹{balance:,.0f}"
)

st.divider()

# Expense data
expense_df = filtered_df[
    filtered_df["type"] == "Expense"
]

# Category analysis
st.header("📊 Spending Analysis")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Category-wise Expenses")

    if not expense_df.empty:

        category_data = expense_df.groupby(
            "category"
        )["amount"].sum().reset_index()

        fig1 = px.bar(
            category_data,
            x="category",
            y="amount",
            color="category",
            title="Expenses by Category",
            labels={
                "category": "Category",
                "amount": "Amount (₹)"
            }
        )

        st.plotly_chart(fig1, width="stretch")

    else:
        st.info("No expense data available.")

with col2:

    st.subheader("Payment Method Distribution")

    if not expense_df.empty:

        payment_data = expense_df.groupby(
            "payment_method"
        )["amount"].sum().reset_index()

        fig2 = px.pie(
            payment_data,
            names="payment_method",
            values="amount",
            hole=0.4,
            title="Expenses by Payment Method"
        )

        st.plotly_chart(fig2, width="stretch")

    else:
        st.info("No expense data available.")

# Monthly expense trend
st.header("📈 Monthly Spending Trend")

if not expense_df.empty:

    expense_df = expense_df.copy()

    expense_df["month"] = expense_df["date"].dt.strftime("%Y-%m")

    monthly_data = expense_df.groupby(
        "month"
    )["amount"].sum().reset_index()

    monthly_data = monthly_data.sort_values("month")

    fig3 = px.line(
        monthly_data,
        x="month",
        y="amount",
        markers=True,
        title="Monthly Expense Trend",
        labels={
            "month": "Month",
            "amount": "Amount (₹)"
        }
    )

    st.plotly_chart(fig3, width="stretch")

else:
    st.info("No monthly expense data available.")

# Automatic spending insights
st.divider()

st.header("💡 Smart Spending Insights")

if not expense_df.empty:

    category_data = expense_df.groupby(
        "category"
    )["amount"].sum()

    highest_category = category_data.idxmax()

    highest_amount = category_data.max()

    st.success(
        f"Your highest spending category is {highest_category} "
        f"with expenses of ₹{highest_amount:,.0f}."
    )

    st.info(
        f"You have recorded {len(filtered_df)} transactions "
        f"with the selected filters."
    )

else:
    st.info("Add or select expense transactions to see insights.")


# Budget Management System
st.divider()

st.header("💰 Monthly Budget Management")

# Create budget file if it does not exist
budget_file = project_folder / "data" / "budgets.csv"

if not budget_file.exists():
    pd.DataFrame(
        columns=["month", "budget"]
    ).to_csv(budget_file, index=False)

budgets = pd.read_csv(budget_file)

# Select month
available_months = sorted(
    df["date"].dt.strftime("%Y-%m").unique()
)

selected_month = st.selectbox(
    "Select Month for Budget",
    available_months,
    key="budget_month"
)

# Set monthly budget
st.subheader("Set Your Monthly Budget")

budget_amount = st.number_input(
    "Enter Budget Amount (₹)",
    min_value=0,
    value=10000,
    step=500
)

if st.button("Save Monthly Budget"):

    budgets = budgets[
        budgets["month"] != selected_month
    ]

    new_budget = pd.DataFrame({
        "month": [selected_month],
        "budget": [budget_amount]
    })

    budgets = pd.concat(
        [budgets, new_budget],
        ignore_index=True
    )

    budgets.to_csv(budget_file, index=False)

    st.success("Monthly budget saved successfully!")

# Calculate monthly expenses
monthly_expense = df[
    (df["type"] == "Expense") &
    (df["date"].dt.strftime("%Y-%m") == selected_month)
]["amount"].sum()

# Get saved budget
budgets = pd.read_csv(budget_file)

saved_budget = budgets[
    budgets["month"] == selected_month
]

if not saved_budget.empty:

    monthly_budget = float(
        saved_budget.iloc[0]["budget"]
    )

    remaining_budget = monthly_budget - monthly_expense

    usage = (
        monthly_expense / monthly_budget
        if monthly_budget > 0 else 0
    )

    st.subheader("Your Budget Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{monthly_budget:,.0f}"
    )

    col2.metric(
        "Amount Spent",
        f"₹{monthly_expense:,.0f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining_budget:,.0f}"
    )

    # Budget progress
    st.write("Budget Usage")

    st.progress(min(usage, 1.0))

    st.write(f"{usage * 100:.1f}% of your budget used")

    if monthly_expense > monthly_budget:

        st.error(
            "⚠️ Warning! You have exceeded your monthly budget."
        )

    elif usage >= 0.8:

        st.warning(
            "⚠️ You have used 80% or more of your budget."
        )

    else:

        st.success(
            "You are managing your budget well!"
        )

else:

    st.info(
        "Please set and save a monthly budget to see your budget analysis."
    )

# ==============================
# ML EXPENSE PREDICTION
# ==============================

from sklearn.linear_model import LinearRegression

st.divider()

st.header("🔮 AI Expense Prediction")

# Select only expense transactions
prediction_data = df[
    df["type"] == "Expense"
].copy()

# Extract month
prediction_data["month"] = (
    prediction_data["date"].dt.to_period("M")
)

# Calculate monthly expenses
monthly_expenses = prediction_data.groupby(
    "month"
)["amount"].sum()

if len(monthly_expenses) < 2:

    st.info("Not enough monthly data for prediction.")

else:

    # Prepare training data
    X = list(range(len(monthly_expenses)))
    y = monthly_expenses.values

    X = pd.DataFrame(
        X,
        columns=["Month_Number"]
    )

    # Train Linear Regression model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next month
    next_month = len(monthly_expenses)

    prediction = model.predict(
        pd.DataFrame(
            [next_month],
            columns=["Month_Number"]
        )
    )

    predicted_expense = max(0, prediction[0])

    # Find next month
    next_month_name = (
        monthly_expenses.index[-1] + 1
    ).strftime("%B %Y")

    st.subheader(
        f"Predicted Expenses for {next_month_name}"
    )

    st.metric(
        "Expected Monthly Expenses",
        f"₹{predicted_expense:,.2f}"
    )

    st.caption(
        "Prediction generated using Linear Regression "
        "based on previous monthly expenses."
    )

st.divider()

# ==============================
# ADD NEW TRANSACTION
# ==============================

st.divider()

st.header("➕ Add New Transaction")

with st.form("add_transaction_form"):

    transaction_date = st.date_input(
        "Transaction Date"
    )

    transaction_type = st.selectbox(
        "Transaction Type",
        ["Expense", "Income"]
    )

    if transaction_type == "Expense":
        category_options = [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Entertainment",
            "Bills",
            "Other"
        ]
    else:
        category_options = [
            "Salary",
            "Freelance",
            "Business",
            "Other"
        ]

    category = st.selectbox(
        "Category",
        category_options
    )

    description = st.text_input(
        "Description"
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=1.0,
        step=100.0
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["UPI", "Cash", "Card", "Bank Transfer"]
    )

    submitted = st.form_submit_button(
        "Save Transaction"
    )

    if submitted:

        if not description.strip():

            st.error("Please enter a transaction description.")

        else:

            new_transaction = pd.DataFrame({
                "transaction_id": [
                    int(df["transaction_id"].max()) + 1
                ],
                "date": [transaction_date],
                "category": [category],
                "description": [description],
                "amount": [amount],
                "payment_method": [payment_method],
                "type": [transaction_type]
            })

            new_transaction.to_csv(
                file_path,
                mode="a",
                header=False,
                index=False
            )

            st.success("Transaction added successfully!")

            st.rerun()

st.header("📋 Transaction History")

st.dataframe(
    filtered_df.sort_values("date", ascending=False),
    width="stretch",
    hide_index=True
)

# Download CSV
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Transactions CSV",
    data=csv_data,
    file_name="spendsense_transactions.csv",
    mime="text/csv"
)

st.caption("SpendSense | Smart Spending Intelligence")
